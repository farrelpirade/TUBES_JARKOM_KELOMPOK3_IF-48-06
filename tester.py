import threading
import subprocess
import sys

def run_client(client_id, mode):
    print(f"--- Memulai Eksekusi Client {client_id} ({mode.upper()}) ---")
    # Memanggil client.py dengan argumen mode yang dipilih user
    # Gunakan "py" atau "python" sesuai dengan environment komputermu
    subprocess.run(["py", "client.py", "-mode", mode])

if __name__ == "__main__":
    print("========================================")
    print("  TESTER BEBAN TINGGI (5 CLIENT KONKUREN) ")
    print("========================================")
    print("Pilih mode pengujian:")
    print("1. TCP (Menguji HTTP Web Server & Caching Proxy)")
    print("2. UDP (Menguji QoS Ping: RTT, Loss, Jitter)")
    print("========================================")
    
    pilihan = input("Masukkan pilihan (1/2): ")
    
    if pilihan == "1" or pilihan.lower() == "tcp":
        mode_terpilih = "tcp"
    elif pilihan == "2" or pilihan.lower() == "udp":
        mode_terpilih = "udp"
    else:
        print("Pilihan tidak valid! Program dibatalkan.")
        sys.exit()

    threads = []
    print(f"\nBersiap menembakkan 5 request {mode_terpilih.upper()} secara bersamaan...")

    # Membuat 5 thread untuk menjalankan 5 client serentak
    for i in range(1, 6):
        # Mengirimkan mode_terpilih ke dalam fungsi target
        t = threading.Thread(target=run_client, args=(i, mode_terpilih))
        threads.append(t)
        t.start()

    # Menunggu semua thread selesai
    for t in threads:
        t.join()
        
    print(f"\n[SELESAI] Pengujian Konkuren 5 Client mode {mode_terpilih.upper()} telah berakhir!")