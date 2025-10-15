import cv2
from http.server import BaseHTTPRequestHandler, HTTPServer
import os, time

class CamHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.rstrip('/') == '/video_feed':
            self.send_response(200)
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
            self.send_header('Content-type', 'multipart/x-mixed-replace; boundary=frame')
            self.end_headers()

            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                print("No se pudo abrir la cámara")
                return

            try:
                while True:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    ret, jpeg = cv2.imencode('.jpg', frame)
                    if not ret:
                        continue

                    self.wfile.write(b'--frame\r\n')
                    self.wfile.write(b'Content-Type: image/jpeg\r\n')
                    self.wfile.write(b'Content-Length: ' + str(len(jpeg)).encode() + b'\r\n\r\n')
                    self.wfile.write(jpeg.tobytes())
                    self.wfile.write(b'\r\n')
                    self.wfile.flush()
                    time.sleep(0.05)
            except (BrokenPipeError, ConnectionResetError):
                print("Cliente desconectado.")
            finally:
                cap.release()
        else:
            if self.path == '/':
                self.path = '/index.html'
            file_path = os.path.join(os.getcwd(), self.path.lstrip('/'))
            if os.path.exists(file_path):
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                with open(file_path, 'rb') as file:
                    self.wfile.write(file.read())
            else:
                self.send_error(404, "Archivo no encontrado")

def run(server_class=HTTPServer, handler_class=CamHandler, port=8001):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Servidor corriendo en http://localhost:{port}/")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
