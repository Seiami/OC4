import pika
import threading

server = 'murabbitmq.ghhsdadqfycscha9.northcentralus.azurecontainer.io'
port = 5672
pawprint = "rrfgvd"
step1_queue = pawprint + "_STEP1"
step2_queue = pawprint + "_STEP2" # Unnecessary?
step1_exchange = "STEP1_WORK_EXCHANGE"
step2_exchange = "STEP2_WORK_EXCHANGE"
credentials = pika.PlainCredentials(pawprint, pawprint)

# Start up connection
connection = pika.Connection(pika.ConnectionParameters(host=server,
                                                       port=port,
                                                       credentials=credentials))
channel = connection.channel()
channel.basic_qos(prefetch_count=1)

# Function to parse incoming XML message
def parse_xml():
    # if not factorial type, reject
    # TODO
    return

# Format outgoing message
def format_msg():
    # TODO: IMPLEMENT
    return

def publish(msg):
    channel.basic_publish(exchange=step1_exchange,
                    routing_key=pawprint,
                    body=msg,
                    # properties=pika.BasicProperties(
                    #     delivery_mode = pika.DeliveryMode.Persistent
                    # )
                    )
    print("Published!")
    

def factorial_callback(ch, method, properties, body):
    print(f"received {body}")
    ch.basic_ack(delivery_tag = method.delivery_tag)
    return


publish("THIS IS A TEST")

channel.basic_consume(queue=step1_queue,
                auto_ack=False,
                on_message_callback=factorial_callback)
print("Waiting for messages....")

    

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