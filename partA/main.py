import add_mult_node
import threading
import pika

server = 'murabbitmq.ghhsdadqfycscha9.northcentralus.azurecontainer.io'
port = 5672
pawprint = "mdw7db"
step0_queue = pawprint + "_STEP0"
step1_queue = pawprint + "_STEP1"
step1_exchange = "STEP1_WORK_EXCHANGE"
step2_exchange = "STEP2_WORK_EXCHANGE"
credentials = pika.PlainCredentials(pawprint, pawprint)


if __name__ == "__main__":
    event = threading.Event()
    connection, channel = add_mult_node.start_connection(server, port, credentials)
    # add_mult_node.publish("Test message", channel, step1_exchange, pawprint)

    try:
        while not event.wait(timeout=0.1):
            add_mult_node.consume(step0_queue, channel)
            
            pass
    except KeyboardInterrupt:
        print('Stopping...')
    finally:
        connection.close()