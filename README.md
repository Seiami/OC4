# OC4
Software Engineering OC Assignment 4

# Instructions to Run
Our nodes' dependencies are located in the requirements.txt file for each part. To install these, first create and run a python venv, then run:
    python -m pip install -r requirements.txt
Spin up node A using the following in the partA directory:
    python main.py
Spin up node B using the following in the partB directory:
    python factorial_node.py

# Student A -- Max Welge

Students in the “Student A” role will read these messages using their component fromt their Step0_queue. The Student A components will be processing messages that look similar to one of the following two messages:
    <Multiply>
        <RequestID>6732ab7d-e210-46de-854e-ffc28295b345</RequestID>
        <Operand>2</Operand>
        <Operand>10</Operand>
    </Multiply>
    Or
    <Add>
        <RequestID>172b5094-a2b5-47e4-a88e-5ddedd8ef7f7</RequestID>
        <Operand>7</Operand>
        <Operand>8</Operand>
    </Add>
    For the Multiply message above, the component would output the following:
    <Factorial>
        <RequestID>6732ab7d-e210-46de-854e-ffc28295b345</RequestID>
        <Operand>20</Operand>
    </Factorial>

The output message would be published to the STEP1_WORK_EXCHANGE exchange with the routing key of the pawprint for the student in the Student B role in your group 

# Student B -- Raquel Fellman

Student B will write a component that will listen on their Step 1 Queue. As messages come in, that look like the above “Factorial” message, the component will compute the factorial of the number (which may be a pretty large number) and output the result to the STEP2_WORK_EXCHANGE exchange. No routing key will be necessary, as all messages from this exchange will go to my result queue. The final result message should look like this (assuming 15 factorial was the request – you can use Scientific Notation if you prefer):

<Factorial>
    <RequestID>172b5094-a2b5-47e4-a88e-5ddedd8ef7f7</RequestID>
    <Operand>15</Operand>
</Factorial>

<Output>
    <RequestID>172b5094-a2b5-47e4-a88e-5ddedd8ef7f7</RequestID>
    <Result>1307674368000</Result>
    <StudentA>pawprint_for_student_A</StudentA>
    <StudentB>pawprint_for_student_B</StudentB>
</Output>