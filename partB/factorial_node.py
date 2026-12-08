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
step1_exchange = "STEP1_WORK_EXCHANGE"
step2_exchange = "STEP2_WORK_EXCHANGE"
credentials = pika.PlainCredentials(pawprint, pawprint)
# Python can dynamically handle any int size
max_int = 1000 # sys.sizemax > 20!, using 1000 for now to cut off if computation is too massive

# Start up connection
connection = pika.Connection(pika.ConnectionParameters(host=server,
                                                       port=port,
                                                       credentials=credentials))
channel = connection.channel()
channel.basic_qos(prefetch_count=1)

# Function to publish error message in the event of validation failure
def publish_error(request_id):
    output = format_msg(-1, request_id)
    publish_output(output)
    
# Function to publish output to JimR's grading queue
def publish_output(msg):
    channel.basic_publish(exchange=step2_exchange,
                    routing_key=pawprint,
                    body=msg,
                    )
    print("Published to output!")
    
# Funciton to format outgoing message
def format_msg(result, request_id):
    output = ET.Element("Output")
        
    ET.SubElement(output, "RequestID").text = str(request_id)
    ET.SubElement(output, "Result").text = str(result)
    ET.SubElement(output, "StudentA").text = partner_pawprint
    ET.SubElement(output, "StudentB").text = pawprint

    output_message = ET.tostring(
        output,
        encoding="utf-8"
    )
    
    return output_message

# Function that runs to consume queue and 
def factorial_callback(ch, method, properties, body):
    root = ET.fromstring(body.decode())
    print(f"received {body.decode()}")
    # Validate input message
    if (root.tag != "Factorial"):
        print("Bad input!")
        publish_error(-1)
        ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
        return
    request_id = root.findtext("RequestID")
    if (request_id is None):
        print("Bad input!")
        publish_error(-1)
        ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
        return
    operand_text = root.findtext("Operand")
    if (operand_text is None):
        print("Bad input!")
        publish_error(request_id)
        ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
        return
    operand = int(operand_text)
    if (operand > max_int or operand < 0):
        print("Input is too computationally complex to calculate or is invalid.")
        publish_error(request_id)
        ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
        return
    
    # Calculate factorial and publish output
    result = math.factorial(operand)
    print(result)
    output = format_msg(result, request_id)
    
    publish_output(output)
    
    ch.basic_ack(delivery_tag = method.delivery_tag)
    
    return

# Spin up consumer
channel.basic_consume(queue=step1_queue,
                auto_ack=False,
                on_message_callback=factorial_callback)

# Only runs when B node is spun up directly
if __name__ == "__main__":
    event = threading.Event()
    try:
       while not event.wait(timeout=0.5):
            print("Waiting for messages....")
            pass
    except KeyboardInterrupt:
        print('Stopping...')
    finally:
        connection.close()