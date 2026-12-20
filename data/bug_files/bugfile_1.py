def factorial(n: int) -> int: #unary operation, factorial
    result = 1
    for i in range(1,n):
        result *= i 
    return result

def calculator():
    print("\n --- Python Calculator ---")
    print("\nBinary Operations: +, - , *, /\n")
    print("\nUnary Operations: abs")
    print("\nEnter 'q' to quit\n")

    binary_ops = ["+", "-", "*", "/"]
    unary_ops = ["abs", "fact"]

    #calculator loop
    while True:
        #user chooses the operation
        print("\nHere are the available operations:\n")
        for operation in binary_ops + unary_ops:
            print(f"{operation} ")

        op = input("\nPlease choose an operation (or 'q' to quit) -> ").strip().lower()

        #end calculator
        if op == 'q':
            print("\nSee ya\n")
            break

        #invalid input
        if op not in binary_ops and op not in unary_ops:
            print("\nInvalid choice. Please try again")
            continue 

        #branch for unary operations
        if op in unary_ops:
            try:
                num1 = int(input("\nPlease enter a number -> "))
            except ValueError:
                print("\nInvalid value. Please enter an actual number")
                continue 

            #perform unary operations. If else tree
            if op == "abs":
                result = abs(num1)
            elif op == "fact":
                result = factorial(num1)

            print(f"\n{op}({num1}) = {result}")
            continue

        #branch for binary operations
        try:
            num1 = int(input("\nPlease enter the first number -> "))
            num2 = int(input("\nPlease enter the second number -> "))
        except ValueError:
            print("\nInvalid values. Please enter actual numbers")
            continue 

        #perform the operations. If else tree
        if op == "+":
            result = num1 + num2
        elif op == "-":
            result = num1 - num2
        elif op == "*":
            result = num1 * num2
        elif op == "/":
            if num2 == 0:
                print("\nDIVIDE BY 0 ERROR")
                continue
            else:
                result = num1 / num2 

        #show the result
        print(f"\n{num1} {op} {num2} = {result}\n")



#run the calculator
if __name__ == "__main__":
    calculator()