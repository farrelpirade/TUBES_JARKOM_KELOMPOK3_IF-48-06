import socket
import threading
import os
import datetime
import sys

# Konfigurasi Port sesuai ketentuan tugas [cite: 264, 274]
TCP_PORT = 8000
UDP_PORT = 9000
HOST = '0.0.0.0' # Menerima koneksi dari semua interface jaringan

class Logger:
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "a", encoding="utf-8") # Mode 'a' (append) agar log tidak tertimpa

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush() # Memaksa sistem langsung menyimpan teks ke file secara real-time

    def flush(self):
        pass

def handle_tcp_client(client_socket, client_address):
    try:
        # Menerima request dari client (Proxy)
        request = client_socket.recv(4096).decode('utf-8')
        if not request:
            return

        # Parsing sederhana HTTP Request 
        # Format: GET /index.html HTTP/1.1
        lines = request.split("\r\n")
        first_line = lines[0].split()
        
        if len(first_line) < 2:
            return

        method = first_line[0]
        file_path = first_line[1].lstrip('/')

        # Default ke index.html jika path kosong
        if file_path == "":
            file_path = "index.html"

        # Trigger sekaligus simulasi 500 dan 502
        if file_path == "502":
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"[{timestamp}] TCP {client_address[0]} - Request: /{file_path} - Status: FAULT INJECTION (Trigger 502)")
            client_socket.sendall(b"Ini balasan rusak yang tidak ada headernya!")
            client_socket.close()
            return
        if file_path == "500":
            timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            print(f"[{timestamp}] TCP {client_address[0]} - Request: /{file_path} - Status: FAULT INJECTION (Trigger 500)")
            angka_error = 1 / 0

        # Mencari file di direktori yang sama
        if os.path.exists(file_path) and os.path.isfile(file_path):
            with open(file_path, "rb") as f:
                content = f.read()
            
            # --- TAMBAHAN: Deteksi Tipe Konten (MIME Type) ---
            if file_path.endswith(".css"):
                content_type = "text/css"
            elif file_path.endswith(".png"):
                content_type = "image/png"
            elif file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
                content_type = "image/jpeg"
            elif file_path.endswith(".js"):
                content_type = "application/javascript"
            else:
                content_type = "text/html; charset=utf-8"
            # ------------------------------------------------

            # Menyusun HTTP Response 200 OK dengan Content-Type dinamis
            response_header = (
                "HTTP/1.1 200 OK\r\n"
                f"Content-Type: {content_type}\r\n"
                f"Content-Length: {len(content)}\r\n"
                "Connection: close\r\n\r\n"
            )
            status_code = "200 OK"
            response_body = content
        else:
            # Penanganan Error 404 Not Found menggunakan file custom
            error_file = "status/404.html"
            
            # Cek apakah file 404.html-nya ada
            if os.path.exists(error_file):
                with open(error_file, "rb") as f:
                    response_body = f.read()
            else:
                # Fallback jika file tidak sengaja terhapus
                response_body = b"<h1>404 Not Found</h1>"

            response_header = (
                "HTTP/1.1 404 Not Found\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(response_body)}\r\n"
                "Connection: close\r\n\r\n"
            )
            status_code = "404 Not Found"

        # Kirim response ke Proxy
        client_socket.sendall(response_header.encode('utf-8') + response_body)

        # Mencatat Log: IP, Path, Timestamp, Status Code 
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{timestamp}] TCP {client_address[0]} - Request: /{file_path} - Status: {status_code}")

    except Exception as e:
        print(f"Error handling TCP client: {e}")
        
        # --- PENANGANAN 500 INTERNAL SERVER ERROR ---
        error_file = "status/500.html"
        
        # Cek apakah file 500.html ada
        if os.path.exists(error_file):
            with open(error_file, "rb") as f:
                response_body = f.read()
        else:
            response_body = b"<h1>500 Internal Server Error</h1>"

        response_header = (
            "HTTP/1.1 500 Internal Server Error\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            f"Content-Length: {len(response_body)}\r\n"
            "Connection: close\r\n\r\n"
        )
        
        # Kirim balasan 500 ke client (proxy)
        try:
            client_socket.sendall(response_header.encode('utf-8') + response_body)
        except:
            pass # Abaikan jika koneksi sudah terputus
        # --------------------------------------------

    finally:
        client_socket.close()

def run_udp_server():
    # Setup UDP Server (QoS Echo) [cite: 273]
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind((HOST, UDP_PORT))
    print(f"UDP Echo Server running on port {UDP_PORT}...")

    while True:
        # Menerima paket UDP dan memantulkannya kembali (Echo) 
        data, addr = udp_socket.recvfrom(1024)
        udp_socket.sendto(data, addr)
        # Log singkat untuk verifikasi UDP
        # print(f"UDP Echo to {addr}")

def run_tcp_server():
    # Setup TCP Server (HTTP) [cite: 263]
    tcp_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    tcp_socket.bind((HOST, TCP_PORT))
    tcp_socket.listen(5)
    print(f"TCP Web Server running on port {TCP_PORT}...")

    while True:
        # Menerima koneksi masuk
        client_sock, client_addr = tcp_socket.accept()
        
        # Multithreading: Spawn thread baru untuk tiap koneksi [cite: 276, 337, 354]
        client_thread = threading.Thread(target=handle_tcp_client, args=(client_sock, client_addr))
        client_thread.daemon = True
        client_thread.start()

if __name__ == "__main__":
    sys.stdout = Logger("log_webserver.txt")
    print(f"\n=== SERVER DINYALAKAN PADA {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")

    try:
        # Menjalankan UDP Server di thread terpisah
        udp_thread = threading.Thread(target=run_udp_server)
        udp_thread.daemon = True
        udp_thread.start()

        # Menjalankan TCP Server di main thread
        run_tcp_server()       
    except KeyboardInterrupt:
        # Menangkap momen ketika kamu menekan Ctrl+C untuk mematikan server
        print("\n[INFO] Web Server dimatikan. Semua riwayat telah berhasil disimpan ke 'log_webserver.txt'.")
        sys.exit(0)