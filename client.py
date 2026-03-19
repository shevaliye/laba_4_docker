import socket
import time
import random
import os
import sys

def run_client(client_name):
    server_host = os.getenv('SERVER_HOST', '127.0.0.1')
    server_port = int(os.getenv('SERVER_PORT', 22123))

    print(f"[{client_name}] Запуск клиента. Подключение к серверу: {server_host}:{server_port}", flush=True)

    msg_counter = 0
    while True:
        sleep_time = random.uniform(2, 5)
        time.sleep(sleep_time)
        
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(5)
                s.connect((server_host, server_port))
                
                message = f"Message_{msg_counter}\n"
                s.sendall(message.encode('utf-8'))
                print(f"[{client_name}] Отправлено на сервер: {message.strip()}", flush=True)

                response_data = s.recv(1024)
                if response_data:
                    response = response_data.decode('utf-8').strip()
                    print(f"[{client_name}] Получен ответ от сервера: {response}", flush=True)
                
                msg_counter += 1
                
        except socket.timeout:
            print(f"[{client_name}] Таймаут при ожидании ответа от сервера.", flush=True)
        except socket.error as e:
            print(f"[{client_name}] Ошибка сети: {e}. Повторная попытка через 5 секунд...", flush=True)
            time.sleep(5)
        except Exception as e:
            print(f"[{client_name}] Непредвиденная ошибка: {e}", flush=True)
            time.sleep(5)

if __name__ == "__main__":
    client_name = os.getenv('CLIENT_NAME', 'Client-Default')
    try:
        run_client(client_name)
    except KeyboardInterrupt:
        print(f"[{client_name}] Клиент остановлен пользователем.", flush=True)
        sys.exit(0)
