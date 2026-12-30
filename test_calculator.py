from calculator import add, subtract, multiply, divide


def test_add():
    assert add(5, 5) == 10
    assert add(-2, 3) == 1
    assert add(0, 0) == 0


def test_subtract():
    assert subtract(10, 5) == 5
    assert subtract(3, 7) == -4


def test_multiply():
    assert multiply(4, 3) == 12
    assert multiply(-2, 5) == -10


def test_divide():
    assert divide(10, 2) == 5
    assert divide(7, 2) == 3.5


def test_divide_by_zero():
    assert divide(10, 0) == "Error: Cannot divide by zero"


if __name__ == "__main__":
    tests = [
        test_add,
        test_subtract,
        test_multiply,
        test_divide,
        test_divide_by_zero,
    ]
    for test in tests:
        test()
        print(f"{test.__name__}: PASSED")
    print(f"\nAll {len(tests)} tests passed!")

