import socket

# --- Routing ---
routes = {}

def route(path):
    def decorator(func):
        routes[path] = func
        return func
    return decorator

@route("/")
def home():
    return "<h1>Home Page</h1>"

@route("/about")
def about():
    return "<h1>About Us</h1>"

# --- HTTP Request Parsing ---
def parse_request(request):
    lines = request.split("\r\n")
    method, path, _ = lines[0].split()
    return method, path

# --- Response Builder ---
def make_response(body, status="200 OK"):
    return f"HTTP/1.1 {status}\r\nContent-Type: text/html\r\n\r\n{body}"

# --- Middleware Example ---
def middleware(handler):
    def wrapper(path):
        print(f"[LOG] Handling {path}")
        return handler(path)
    return wrapper

def handle_request(path):
    return routes.get(path, lambda: "<h1>404 Not Found</h1>")()

handle_request = middleware(handle_request)

# --- Socket Server ---
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("localhost", 8080))
server.listen(5)
print("Server running on http://localhost:8080")

while True:
    client, addr = server.accept()
    request = client.recv(1024).decode()
    if not request:
        client.close()
        continue

    method, path = parse_request(request)
    body = handle_request(path)
    response = make_response(body)
    client.send(response.encode())
    client.close()