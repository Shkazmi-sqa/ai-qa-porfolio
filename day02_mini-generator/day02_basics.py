# Strings (text)
requirement = "User can log in with email and password"

# Numbers
max_attempts = 5

# Lists (like multiple test cases or steps)
steps = ["Open login page", "Enter email", "Enter password", "Click Login"]

# Boolean (True/False)
login_successful = True

print(requirement)
print(max_attempts)
print(steps)
print(login_successful)

for step in steps:
    print("Step:", step)
if login_successful:
    print("Test Passed ✅")
else:
    print("Test Failed ❌")
def run_login_test(email, password):
    print("Testing login with:", email, "/", password)
    if email == "test@example.com" and password == "correct123":
        return "PASS"
    else:
        return "FAIL"

# Calling the function
result = run_login_test("test@example.com", "wrongpass")
print("Result:", result)
