import socket

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))

        print("Connected to server.")
        print("Comenzi disponibile:")
        print("ADD key value")
        print("GET key")
        print("REMOVE key")
        print("LIST")
        print("COUNT")
        print("CLEAR")
        print("UPDATE key new_value")
        print("POP key")
        print("QUIT")

        while True:
            command = input("client> ").strip()
            if not command:
                continue

            s.sendall((command + "\n").encode("utf-8"))

            data = s.recv(BUFFER_SIZE)
            if not data:
                print("Server closed connection.")
                break

            response = data.decode("utf-8").strip()
            print("Server response:", response)

            if command.upper() == "QUIT":
                break


if __name__ == "__main__":
    main()