import socket
import time
import sys
import argparse

# Konfigurasi Jaringan
PROXY_HOST = '10.115.198.204' # Ubah ke IP Laptop B jika beda perangkat
PROXY_PORT = 8080
SERVER_HOST = '10.115.198.103' # Ubah ke IP Laptop A jika beda perangkat
SERVER_PORT = 9000 # Port UDP Server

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

def run_tcp_client(path="/index.html"):
    """Mode HTTP (TCP) untuk meminta file via Proxy"""
    try:
        # Membuat socket TCP
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((PROXY_HOST, PROXY_PORT))
        
        # Menyusun HTTP GET Request [cite: 311, 482]
        request = f"GET {path} HTTP/1.1\r\nHost: {PROXY_HOST}\r\nConnection: close\r\n\r\n"
        
        print(f"Mengirim Request ke Proxy ({PROXY_HOST}:{PROXY_PORT}):\n{request}")
        client_socket.sendall(request.encode('utf-8'))
        
        # Menerima response
        response = b""
        while True:
            part = client_socket.recv(4096)
            if not part:
                break
            response += part
            
        # Menampilkan response HTML di terminal [cite: 312]
        print("=== RESPONSE DARI SERVER/PROXY ===")
        print(response.decode('utf-8', errors='ignore'))
        
    except Exception as e:
        print(f"Error pada mode TCP: {e}")
    finally:
        client_socket.close()

def run_udp_client(num_packets=10):
    """Mode QoS (UDP) untuk mengukur RTT, Packet Loss, dan Jitter"""
    # Membuat socket UDP
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.settimeout(1.0) # Timeout per paket: maksimal 1 detik [cite: 321, 416]
    
    print(f"Memulai pengujian UDP QoS ke {SERVER_HOST}:{SERVER_PORT} ({num_packets} paket)...\n")
    
    rtt_list = []
    lost_packets = 0
    total_bytes_received = 0
    start_test_time = time.time()

    for seq in range(1, num_packets + 1):
        send_time = time.time()
        # Format payload: "Ping <seq> <timestamp>" [cite: 315, 417]
        message = f"Ping {seq} {send_time}"
        
        try:
            udp_socket.sendto(message.encode('utf-8'), (SERVER_HOST, SERVER_PORT))
            
            # Menunggu echo (pantulan) dari server
            data, _ = udp_socket.recvfrom(1024)
            recv_time = time.time()
            
            # Menghitung RTT dalam milidetik 
            rtt_ms = (recv_time - send_time) * 1000
            rtt_list.append(rtt_ms)
            total_bytes_received += len(data)
            
            print(f"Reply dari {SERVER_HOST}: seq={seq} time={rtt_ms:.2f} ms")
            
        except socket.timeout:
            lost_packets += 1
            print(f"Request timed out untuk paket {seq}") #[cite: 323]
            
    end_test_time = time.time()
    test_duration = end_test_time - start_test_time

    # Menghitung Statistik Akhir 
    print("\n--- Statistik QoS UDP ---")
    
    # 1. Packet Loss
    loss_percentage = (lost_packets / num_packets) * 100 #[cite: 419]
    print(f"Packets: Sent = {num_packets}, Received = {num_packets - lost_packets}, Lost = {lost_packets} ({loss_percentage:.1f}% loss)")
    
    if rtt_list:
        # 2. RTT (Min/Avg/Max) 
        min_rtt = min(rtt_list)
        max_rtt = max(rtt_list)
        avg_rtt = sum(rtt_list) / len(rtt_list)
        print(f"RTT (ms): Min = {min_rtt:.2f}, Avg = {avg_rtt:.2f}, Max = {max_rtt:.2f}")
        
        # 3. Jitter (Deviasi selisih RTT berturut-turut) 
        jitter = 0.0
        if len(rtt_list) > 1:
            differences = [abs(rtt_list[i] - rtt_list[i-1]) for i in range(1, len(rtt_list))]
            jitter = sum(differences) / len(differences)
        print(f"Jitter: {jitter:.2f} ms")
        
        # 4. Throughput
        throughput_bps = (total_bytes_received * 8) / test_duration
        throughput_kbps = throughput_bps / 1000
        print(f"Throughput: {throughput_kbps:.2f} kbps") #[cite: 419]
    else:
        print("Koneksi gagal 100%. Tidak ada statistik RTT yang bisa dihitung.")

    udp_socket.close()

if __name__ == "__main__":
    # Aktifkan pencatatan log
    sys.stdout = Logger("log_client.txt")

    # Menggunakan argparse untuk menangani command line arguments 
    parser = argparse.ArgumentParser(description="Client untuk HTTP (TCP) dan QoS (UDP)")
    parser.add_argument('-mode', choices=['tcp', 'udp'], required=True, help="Pilih mode: tcp atau udp")
    parser.add_argument('-path', default='/index.html', help="Path file untuk HTTP request")
    
    args = parser.parse_args()

    try:
        if args.mode == 'tcp':
            run_tcp_client(args.path)
        elif args.mode == 'udp':
            run_udp_client()
    except KeyboardInterrupt:
        print("\n[INFO] Pengujian dibatalkan oleh user.")
    finally:
        print("\n[INFO] Eksekusi selesai. Log telah disimpan ke 'log_client.txt'.")