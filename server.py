import socket
import threading
import queue
import sys

class Server:
    def __init__(self, port):
        self.port = port
        self.message_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.server_socket = None

    def start(self):
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server_socket.bind(('0.0.0.0', self.port))
            self.server_socket.listen(5)
            print(f"[SERVER] Сервер запущен на порту {self.port}", flush=True)
        except Exception as e:
            print(f"[SERVER ERROR] Ошибка запуска сервера: {e}", flush=True)
            return

        processor_thread = threading.Thread(target=self.process_messages)
        processor_thread.daemon = True
        processor_thread.start()

        try:
            while not self.stop_event.is_set():
                client_socket, addr = self.server_socket.accept()
                print(f"[SERVER] Принято соединение от {addr}", flush=True)
                client_thread = threading.Thread(target=self.handle_client, args=(client_socket, addr))
                client_thread.daemon = True
                client_thread.start()
        except KeyboardInterrupt:
            print("[SERVER] Завершение работы сервера...", flush=True)
        finally:
            self.stop_event.set()
            if self.server_socket:
                self.server_socket.close()

    def handle_client(self, client_socket, addr):
        with client_socket:
            while not self.stop_event.is_set():
                try:
                    data = client_socket.recv(1024)
                    if not data:
                        break
                    msg = data.decode('utf-8').strip()

                    self.message_queue.put(f"{msg} (от {addr[0]}:{addr[1]})")

                    response = f"SERVER_ACK: Получено сообщение '{msg}'\n"
                    client_socket.sendall(response.encode('utf-8'))
                    
                except Exception as e:
                    print(f"[SERVER ERROR] Ошибка при работе с клиентом {addr}: {e}", flush=True)
                    break

    def process_messages(self):
        while not self.stop_event.is_set():
            try:
                msg = self.message_queue.get(timeout=1)
                print(f"[SERVER PROCESSOR] Обработано: {msg}", flush=True)
                self.message_queue.task_done()
            except queue.Empty:
                continue

if __name__ == "__main__":
    server = Server(22123)
    server.start()
