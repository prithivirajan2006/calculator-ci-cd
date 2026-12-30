def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        return "Error: Cannot divide by zero"
    return a / b


def main():
    print("Simple Calculator")
    print("Operations: +  -  *  /")

    while True:
        op = input("\nEnter operation (+, -, *, /) or 'q' to quit: ").strip()
        if op.lower() == "q":
            print("Goodbye!")
            break

        if op not in ("+", "-", "*", "/"):
            print("Invalid operation. Please choose +, -, *, or /.")
            continue

        try:
            a = float(input("Enter first number: "))
            b = float(input("Enter second number: "))
        except ValueError:
            print("Invalid input. Please enter valid numbers.")
            continue

        if op == "+":
            result = add(a, b)
        elif op == "-":
            result = subtract(a, b)
        elif op == "*":
            result = multiply(a, b)
        else:
            result = divide(a, b)

        print("Result:", result)


if __name__ == "__main__":
    main()
