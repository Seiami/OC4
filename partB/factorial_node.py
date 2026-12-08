import pika
import threading
import xml.etree.ElementTree as ET
import sys
import math

server = 'murabbitmq.ghhsdadqfycscha9.northcentralus.azurecontainer.io'
port = 5672
pawprint = "rrfgvd"
partner_pawprint = "mdw7db"
step1_queue = pawprint + "_STEP1"
step2_queue = pawprint + "_STEP2" # Unnecessary?
step1_exchange = "STEP1_WORK_EXCHANGE"
step2_exchange = "STEP2_WORK_EXCHANGE"
credentials = pika.PlainCredentials(pawprint, pawprint)
max_int = sys.maxsize # max local int size

# Start up connection
connection = pika.Connection(pika.ConnectionParameters(host=server,
                                                       port=port,
                                                       credentials=credentials))
channel = connection.channel()
channel.basic_qos(prefetch_count=1)

# Test function to public to input queue
def publish_input(msg):
    channel.basic_publish(exchange=step1_exchange,
                    routing_key=pawprint,
                    body=msg
                    )
    print("Published input!")
    
# Function to publish output to JimR's grading queue
def publish_output(msg):
    channel.basic_publish(exchange=step2_exchange,
                    routing_key=pawprint,
                    body=msg,
                    )
    print("Published to output!")
    
# Funciton to format outgoing message
# <Output>
    # <RequestID>172b5094-a2b5-47e4-a88e-5ddedd8ef7f7</RequestID>
    # <Result>1307674368000</Result>
    # <StudentA>pawprint_for_student_A</StudentA>
    # <StudentB>pawprint_for_student_B</StudentB>
# </Output>
def format_msg(result, request_id):
    msg = (
            f"<Output>"
            f"<RequestID>{request_id}</RequestID>"
            f"<Result>{result}</Result>"
            f"<StudentA>{partner_pawprint}</StudentA>"
            f"<StudentB>{pawprint}</StudentB>"
            f"</Output>"
        )
    return msg


# <Factorial>
    # <RequestID>172b5094-a2b5-47e4-a88e-5ddedd8ef7f7</RequestID>
    # <Operand>15</Operand>
# </Factorial>
def factorial_callback(ch, method, properties, body):
    root = ET.fromstring(body.decode())
    print(f"received {body.decode()}")
    # Validate input message
    if (root.tag != "Factorial"):
        print("Bad input!")
        format_msg(-1, -1)
        return
    request_id = root.findtext("RequestID")
    if (request_id is None):
        print("Bad input!")
        format_msg(-1, -1)
        return
    operand_text = root.findtext("Operand")
    if (operand_text is None):
        print("Bad input!")
        format_msg(-1, -1)
        return
    operand = int(operand_text)
    if (operand > max_int or operand < 0):
        print("Input would cause overflow or is invalid.")
        format_msg(-1, request_id)
        return
    
    # Calculate factorial and publish output
    result = math.factorial(operand)
    print(result)
    output = format_msg(result, request_id)
    
    ch.basic_ack(delivery_tag = method.delivery_tag)
    
    publish_output(output)
    
    return


publish_input("<Factorial><RequestID>172b5094-a2b5-47e4-a88e-5ddedd8ef7f7</RequestID><Operand>15</Operand></Factorial>")

print("Waiting for messages....")

channel.basic_consume(queue=step1_queue,
                auto_ack=False,
                on_message_callback=factorial_callback)

    

# Only runs when B node is spun up directly
if __name__ == "__main__":
    event = threading.Event()
    
    try:
       while not event.wait(timeout=0.5):
            pass
    except KeyboardInterrupt:
        print('Stopping...')
    finally:
        connection.close()