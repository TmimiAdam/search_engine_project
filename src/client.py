import socket

# --- CONSTANTS ---
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 52300
BUFFER_SIZE = 4096 # Large buffer to receive long search results
ENDING_MSG = "q"

def start_client():
    """
    Connects to the search server and handles user input.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            print(f"[Client] Connecting to {SERVER_HOST}:{SERVER_PORT}...")
            s.connect((SERVER_HOST, SERVER_PORT))
            print("[Client] Connection established.")

            # Receive welcome message
            server_response = s.recv(BUFFER_SIZE).decode('utf-8')
            print(f"[Server] {server_response}")

            while True:
                user_input = input("[Client] Enter keyword: ")
                s.sendall(user_input.encode('utf-8'))

                if user_input.lower() == ENDING_MSG:
                    print("[Client] Closing connection.")
                    break

                # Wait for search results
                data = s.recv(BUFFER_SIZE)
                print(data.decode('utf-8'))

    except ConnectionRefusedError:
        print("[Error] Could not connect to server. Is it running?")
    except Exception as e:
        print(f"[Error] An error occurred: {e}")

if __name__ == "__main__":
    start_client()