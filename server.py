import socket
from urllib.parse import parse_qs  #decodes form data like "id=jaewan&password=1234"

#login: hard-coded accounts for practice (id -> password)
USERS = {'jaewan': '1234'}

server_socket = socket.socket()
server_socket.bind((str(socket.gethostbyname(socket.gethostname())), 1234))
server_socket.listen()
print('Access http://' + socket.gethostbyname(socket.gethostname()) + ':1234')  #show the address to open


#login: builds the page shown after the form is submitted
def handle_login(body):
    #parse the form data
    form = parse_qs(body)                     #{'id': ['jaewan'], 'password': ['1234']}
    user_id = form.get('id', [''])[0]
    password = form.get('password', [''])[0]

    if USERS.get(user_id) == password and user_id != '':
        message = '<h2>Welcome, ' + user_id + '!</h2>'
    else:
        message = '<h2>Wrong id or password</h2>'

    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Login</title></head><body>'
            + message
            + '<a href="form.html">Back to the form</a> | <a href="index.html">Home</a>'
            + '</body></html>')


while True:
    #wait for client connections
    client_connection, client_address = server_socket.accept()

    #get the client request
    request_bytes = client_connection.recv(1024)  #keep the raw bytes so the body can be measured
    request = request_bytes.decode()

    #parse HTTP headers
    headers = request.split('\n')
    if len(headers[0].split()) < 2:              #skip empty/broken requests instead of crashing
        client_connection.close()
        continue
    method = headers[0].split()[0]               #GET or POST
    filename = headers[0].split()[1]
    filename = filename.split('?')[0]            #drop "?a=b" so it doesn't become part of the file name

    #login: a POST to /login comes from form.html
    if method == 'POST' and filename == '/login':
        print(headers[0])                        #print only the first line, so the password isn't logged

        #the form data is the body, after the blank line between headers and body
        head, _, body = request_bytes.partition(b'\r\n\r\n')
        content_length = 0
        for line in head.decode().split('\r\n'):
            if line.lower().startswith('content-length:'):
                content_length = int(line.split(':')[1])
        while len(body) < content_length:        #the body may arrive in more than one piece
            body += client_connection.recv(1024)

        content = handle_login(body.decode())
        response = 'HTTP/1.0 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n\r\n' + content
        client_connection.sendall(response.encode())
        client_connection.close()                #end the connection so the browser stops loading
        continue
    #login part ends here; everything below serves files as before

    print(request)

    # Get the content of the file
    if filename == '/':
        filename = '/index.html'

    #send 404 instead of crashing when a file doesn't exist (e.g. /favicon.ico)
    try:
        fin = open('.' + filename, encoding='utf-8')
        content = fin.read()
        fin.close()
        status = '200 OK'
    except (FileNotFoundError, IsADirectoryError, UnicodeDecodeError):
        content = '<h1>404 Not Found</h1>'
        status = '404 Not Found'

    """
    # Get the content of htdocs/index.html
    fin = open('./index.html')
    content = fin.read()
    fin.close()
    """

    # Send HTTP response
    #added Content-Type so Korean text (폼, 기술소개, ...) shows correctly
    response = 'HTTP/1.0 ' + status + '\r\nContent-Type: text/html; charset=utf-8\r\n\r\n' + content
    client_connection.sendall(response.encode())
    client_connection.close()                    #end the connection so the browser stops loading

# Close socket
server_socket.close()
