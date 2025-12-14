## Hive MCP Server

![Students search in use in the Copilot](assets/chat_sample.png)

### DataSet

datasets\student_math_clean.csv

### Setting up the environment

Requirments: python 3 and pip

1. Create a new virtual environment: python -m venv /.venv/
2. Activate venv (source .venv/bin/activate for linux/mac or .venv/Scripts/activate for Windows)
3. Install requirements pip install -r requirements.txt

### Running the server

python .\server.py
server will be running at http://127.0.0.1:8000/mcp

### Setting up the client (VSCode - Copilot)

1. Configure VSCode - Copilot
https://code.visualstudio.com/docs/copilot/customization/mcp-servers#_add-an-mcp-server-from-the-github-mcp-server-registry

2. Copy mcp.json to .vscode folder 

3. Open the mcp.json file in the VSCode and start the server

![Start the server](assets/copilot_servers.png)

4. Ask a question in the chat refering to the math-students-mcp tool prefering the Claude models.

![Students search in use in the Copilot](assets/chat_sample.png)

