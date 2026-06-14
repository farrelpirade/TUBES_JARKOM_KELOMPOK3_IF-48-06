import socket
import threading
import os
import time
import sys

# --- TAMBAHKAN KELAS INI DI BAWAH IMPORT ---
class Logger:
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "a", encoding="utf-8")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush() 

    def flush(self):
        pass

PROXY_HOST = '0.0.0.0'
PROXY_PORT = 8080
SERVER_HOST = '10.115.198.99' # IP dari Web Server
SERVER_PORT = 8000
CACHE_DIR = "cache_data"

if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

cache_lock = threading.Lock()

def generate_error_response(status_code, message):
    """Fungsi pembantu untuk membuat HTTP error response menggunakan file custom."""
    error_file = f"status/{status_code}.html"
    
    if os.path.exists(error_file):
        with open(error_file, "rb") as f:
            body = f.read()
    else:
        body = f"<h1>{status_code} {message}</h1>".encode('utf-8')

    header = (
        f"HTTP/1.1 {status_code} {message}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n\r\n"
    )
    return header.encode('utf-8') + body

def handle_client(client_socket, client_address):
    start_time = time.time()
    
    try:
        # 1. Menerima request dari Client
        request = client_socket.recv(4096)
        if not request:
            return

        request_text = request.decode('utf-8', errors='ignore')
        first_line = request_text.split('\r\n')[0]
        
        if len(first_line.split()) < 2:
            return
            
        method, url = first_line.split()[0], first_line.split()[1]
        
        # Penamaan file cache sederhana (mengganti '/' menjadi '_')
        if url == "/":
            url = "/index.html"
        cache_filename = url.replace("/", "_")
        cache_path = os.path.join(CACHE_DIR, cache_filename)

        # 2. Cek Cache (Cache HIT) [cite: 289]
        if os.path.exists(cache_path):
            with open(cache_path, "rb") as f:
                response = f.read()
            
            client_socket.sendall(response)
            
            # Hitung waktu respons
            response_time = (time.time() - start_time) * 1000
            print(f"[HIT] {client_address[0]} - {url} - {response_time:.2f}ms")
            return

        # 3. Jika tidak ada di Cache (Cache MISS) [cite: 290]
        try:
            # Hubungkan ke Web Server [cite: 279]
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.settimeout(2.0) # Timeout 2 detik
            server_socket.connect((SERVER_HOST, SERVER_PORT))
            
            # Teruskan request dari client ke server
            server_socket.sendall(request)
            
            # Terima balasan dari server secara penuh
            response = b""
            while True:
                part = server_socket.recv(4096)
                if not part:
                    break
                response += part
                
            server_socket.close()

            # Simpan balasan ke dalam Cache [cite: 288]
            # Pastikan respons valid (misal mengandung HTTP/1.1 200 OK)
            if b"200 OK" in response:
                if not os.path.exists(CACHE_DIR):
                    os.makedirs(CACHE_DIR)
                with open(cache_path, "wb") as f:
                    f.write(response)

            # --- TAMBAHAN LOGIKA 502 BAD GATEWAY ---
            # Jika balasan dari server tidak diawali dengan "HTTP/", berarti cacat!
            if not response.startswith(b"HTTP/"):
                raise ValueError("Balasan dari server cacat/tidak standar")
            # ---------------------------------------

            # Kembalikan respons ke client
            client_socket.sendall(response)
            
            # Hitung waktu respons
            response_time = (time.time() - start_time) * 1000
            print(f"[MISS] {client_address[0]} - {url} - {response_time:.2f}ms")

        # 4. Penanganan Galat Server [cite: 292, 293]
        except (socket.timeout, ConnectionRefusedError):
            error_response = generate_error_response("504", "Gateway Timeout")
            client_socket.sendall(error_response)
            response_time = (time.time() - start_time) * 1000
            print(f"[ERROR 504] {client_address[0]} - {url} - {response_time:.2f}ms")
            
        except Exception as e:
            error_response = generate_error_response("502", "Bad Gateway")
            client_socket.sendall(error_response)
            response_time = (time.time() - start_time) * 1000
            print(f"[ERROR 502] {client_address[0]} - {url} - {response_time:.2f}ms")

    except Exception as e:
        print(f"Proxy error with client {client_address}: {e}")
    finally:
        client_socket.close()

def run_proxy():
    proxy_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    proxy_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    proxy_socket.bind((PROXY_HOST, PROXY_PORT))
    proxy_socket.listen(10)
    print(f"Proxy Server listening on port {PROXY_PORT}...")
    print(f"Forwarding to Web Server at {SERVER_HOST}:{SERVER_PORT}")

    while True:
        client_sock, client_addr = proxy_socket.accept()
        # Multithreading: 1 Thread per koneksi Client 
        proxy_thread = threading.Thread(target=handle_client, args=(client_sock, client_addr))
        proxy_thread.daemon = True
        proxy_thread.start()

if __name__ == "__main__":
    # Mengaktifkan pencatatan log
    sys.stdout = Logger("log_proxy.txt")
    
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n=== PROXY DINYALAKAN PADA {timestamp} ===")

    try:
        run_proxy()
    except KeyboardInterrupt:
        print("\n[INFO] Proxy Server dimatikan. Semua riwayat telah berhasil disimpan ke 'log_proxy.txt'.")
        sys.exit(0)