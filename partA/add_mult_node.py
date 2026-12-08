import pika
import threading

import xml.etree.ElementTree as ET

def multiply(a, b):
    return a * b

def add(a, b):
    return a + b

def add_or_mult(ch, method, properties, body):
    root = ET.fromstring(body)
    request_id = root.find("RequestID").text
    operands = root.findall("Operand")

    a = int(operands[0].text)
    b = int(operands[1].text)

    if root.tag == "Multiply":
        result = multiply(a, b)
    elif root.tag == "Add":
        result = add(a, b)

    output = ET.Element("Factorial")

    ET.SubElement(output, "RequestID").text = request_id
    ET.SubElement(output, "Operand").text = str(result)

    output_message = ET.tostring(
        output,
        encoding="utf-8"
    )

    ch.basic_publish(
        exchange="STEP1_WORK_EXCHANGE",
        routing_key= "rrfgvd",
        body=output_message,
        # properties=pika.BasicProperties(
        #     content_type="application/xml",
        #     delivery_mode=2
        # )
    )
    print(f"Sent with operands {a} and {b}")

    # ch.basic_ack(delivery_tag=method.delivery_tag)
def start_connection(server, port, credentials):

    connection = pika.Connection(pika.ConnectionParameters(host=server,
                                                       port=port,
                                                       credentials=credentials))
    channel = connection.channel()
    channel.basic_qos(prefetch_count=1)

    return connection, channel


# unused
def publish(msg, channel, step1_exchange, pawprint):
    channel.basic_publish(exchange=step1_exchange,
                    routing_key=pawprint,
                    body=msg,
                    # properties=pika.BasicProperties(
                    #     delivery_mode = pika.DeliveryMode.Persistent
                    # )
                    )
    print("Published!")



def consume(step1_queue, channel):
    channel.basic_consume(queue=step1_queue,
                    auto_ack=False,
                    on_message_callback=add_or_mult)
    print("Waiting for messages....")