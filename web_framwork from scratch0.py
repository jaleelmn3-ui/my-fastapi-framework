import socket
import json

class MyFramework:
    def __init__(self):
        self.routes = {}

    # Ye FastAPI wala @app.get() hai
    def get(self, path):
        def decorator(func):
            self.routes[("GET", path)] = func
            return func
        return decorator

    def handle_request(self, method, path):
        print(f"[LOG] {method} {path}")
        func = self.routes.get((method, path))
        if not func:
            return "404 Not Found", "<h1>404 Not Found</h1>", "text/html"
        
        result = func()
        # Agar dict return hua to JSON bhejo - FastAPI ki tarah
        if isinstance(result, dict):
            return "200 OK", json.dumps(result), "application/json"
        # Agar string return hua to HTML bhejo
        return "200 OK", result, "text/html"

app = MyFramework()

@app.get("/")
def home():
    return {"message": "Home Page - My Framework is running!"}

@app.get("/about")
def about():
    return {"message": "About Us", "made_with": "Python Socket"}

@app.get("/users")
def users():
    return {"users": ["Ali", "Ahmed", "Sara"]}

# --- Server ---
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("0.0.0.0", 8080))
server.listen(5)
print("Server running on http://localhost:8080")

while True:
    client, addr = server.accept()
    request = client.recv(1024).decode()
    if not request:
        client.close()
        continue

    try:
        lines = request.split("\r\n")
        method, path, _ = lines[0].split()
    except:
        client.close()
        continue

    status, body, content_type = app.handle_request(method, path)
    response = f"HTTP/1.1 {status}\r\nContent-Type: {content_type}\r\n\r\n{body}"
    client.send(response.encode())
    client.close()
