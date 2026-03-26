import os
from http.server import HTTPServer, BaseHTTPRequestHandler

# O Render injeta a porta automaticamente nesta variável de ambiente
PORT = int(os.environ.get("PORT", 8000)) 

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', PORT), CommandHandler)
    print(f"Servidor iniciado na porta {PORT}")
    server.serve_forever()

def load_data():
    if not os.path.exists(DATA_FILE): 
        return {"pause": False, "last_close_orders": 0, "last_restart": 0, "start_time": "09:00", "end_time": "18:00"}
    with open(DATA_FILE, 'r') as f: return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w') as f: json.dump(data, f)

class CommandHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        data = load_data()
        if self.path == '/status':
            self.send_response(200); self.send_header('Content-type', 'application/json'); self.end_headers()
            self.wfile.write(json.dumps(data).encode())
        elif self.path == '/': # Painel Visual para celular
            self.send_response(200); self.send_header('Content-type', 'text/html'); self.end_headers()
            status_cor = "#ff4444" if data["pause"] else "#00c851"
            html = f'''<body style="background:#000;color:#fff;text-align:center;font-family:sans-serif;padding:50px;">
                <h1>PAINEL EA MESTRE</h1>
                <h2 style="color:{status_cor}">STATUS: {"PAUSADO" if data["pause"] else "OPERANDO"}</h2>
                <button onclick="fetch('/update',{{method:'POST',body:JSON.stringify({{pause:true}})}}).then(()=>location.reload())" style="padding:20px;background:#ff4444;color:#fff;border:none;border-radius:10px;margin:10px;cursor:pointer;">PAUSAR</button>
                <button onclick="fetch('/update',{{method:'POST',body:JSON.stringify({{pause:false}})}}).then(()=>location.reload())" style="padding:20px;background:#00c851;color:#fff;border:none;border-radius:10px;margin:10px;cursor:pointer;">LIGAR</button>
            </body>'''
            self.wfile.write(html.encode())

    def do_POST(self):
        if self.path == '/update':
            content_length = int(self.headers['Content-Length'])
            new_commands = json.loads(self.rfile.read(content_length).decode())
            data = load_data()
            for key in ["pause", "start_time", "end_time"]:
                if key in new_commands: data[key] = new_commands[key]
            save_data(data)
            self.send_response(200); self.send_header('Content-type', 'application/json'); self.end_headers()
            self.wfile.write(b'{"status":"success"}')

if __name__ == '__main__':
    http.server.HTTPServer(('0.0.0.0', PORT), CommandHandler).serve_forever()
