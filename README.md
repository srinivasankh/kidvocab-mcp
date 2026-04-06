# KidVocab MCP Server

A vocabulary learning MCP server for 10-year-old children in the UK, aligned with the KS2 Year 5/6 statutory spelling list. Connect it to Claude Desktop and let your child learn English words through explanations, quizzes, and stories.

## What it does

Three tools your child can use through Claude:

| Tool | What it does |
|---|---|
| `explain_word` | Explains any word simply with a UK-context example and a fun fact |
| `quiz_me` | Generates a multiple-choice quiz from the KS2 word list |
| `word_in_a_story` | Writes a short imaginative story featuring a word naturally in context |

## Requirements

- Python 3.10+
- Claude Desktop (or any MCP-compatible client)

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/your-username/kidvocab-mcp.git
cd kidvocab-mcp
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate        # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Get your API key

Choose any secret string as your API key — for example `myfamily2024`. You will use this in the next step.

### 4. Add to Claude Desktop

Open your Claude Desktop config file:

- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

Add this to the `mcpServers` section (replace the paths and key with your own):

```json
{
  "mcpServers": {
    "kidvocab": {
      "command": "/absolute/path/to/kidvocab-mcp/.venv/bin/python",
      "args": ["/absolute/path/to/kidvocab-mcp/server.py"],
      "env": {
        "KIDVOCAB_API_KEY": "your-secret-key-here"
      }
    }
  }
}
```

**Example for macOS** (if you cloned to your home folder):

```json
{
  "mcpServers": {
    "kidvocab": {
      "command": "/Users/yourname/kidvocab-mcp/.venv/bin/python",
      "args": ["/Users/yourname/kidvocab-mcp/server.py"],
      "env": {
        "KIDVOCAB_API_KEY": "myfamily2024"
      }
    }
  }
}
```

### 5. Restart Claude Desktop

The KidVocab tools will now be available in every conversation.

## How to use it

Once connected, your child can simply talk to Claude naturally:

> "What does 'mischievous' mean?"
> "Quiz me on vocabulary!"
> "Can you write a story using the word 'exaggerate'?"
> "Quiz me on emotion words."

Claude will use the KidVocab tools automatically and respond in a friendly, encouraging tone.

## Word list

The server uses the official UK KS2 Year 5/6 statutory spelling list — the 100 words children are expected to know by the end of primary school. Words are tagged by category (description, emotions, nature, action, society) so quizzes can be filtered by topic.

## Sharing with others

Share your API key with anyone you want to give access. They follow the same setup steps above and use your key. To revoke access, simply change the key in your Claude Desktop config.

## Troubleshooting

**Server won't start — "KIDVOCAB_API_KEY is not set"**
Make sure the `env` block is inside the correct server entry in `claude_desktop_config.json`.

**"Could not load word list"**
Check that `words.json` is in the same folder as `server.py`.

**Tools don't appear in Claude Desktop**
Restart Claude Desktop after editing the config file.
