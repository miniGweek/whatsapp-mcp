# WhatsApp MCP via Twilio

Use Claude Desktop to send and review WhatsApp messages through Twilio.

This project is for people who want a personal or small-ops assistant that can help with WhatsApp messages. You can save simple contact names, send text messages, and check recent replies.

## Before You Start

You need three things:

- Claude Desktop installed.
- A Twilio account.
- A Twilio WhatsApp sender.

Important: this does not send from your normal personal WhatsApp app. Twilio uses the WhatsApp Business Platform. You can start with the Twilio WhatsApp Sandbox, or use a real approved WhatsApp sender later.

## The Easiest Setup

1. Download or clone this project.
2. Open a terminal in the project folder.
3. Run:

```bash
python3 scripts/setup_wizard.py
```

If your computer says `python3` is not found, install Python first:

- Windows or macOS: download Python from [python.org](https://www.python.org/downloads/). On Windows, tick "Add python.exe to PATH" during install.
- macOS with Homebrew: run `brew install python`.

Then close and reopen your terminal and try `python3 --version`.

The wizard will:

- Ask for your Twilio Account SID.
- Ask for your Twilio Auth Token.
- Ask for your Twilio WhatsApp sender.
- Install the connector locally.
- Create a local settings file.
- Print the Claude Desktop configuration you need to add. The printed config points Claude to your local settings file; it does not print your Twilio Auth Token.

Your Twilio Auth Token is saved only in your local `.env` file. That file is ignored by git.

## Add It To Claude Desktop

After the setup wizard finishes, copy the printed configuration into Claude Desktop's MCP config file. Open that file with a normal text editor, paste the block, and save it.

The wizard prints the usual location of that file for your computer.

Then fully quit and reopen Claude Desktop.

## Where To Find The Twilio Details

In Twilio, you are looking for:

- Account SID.
- Auth Token.
- WhatsApp sender, which looks like `whatsapp:+15551230000`.

For a first test, use the Twilio WhatsApp Sandbox. It is easier than setting up a full approved WhatsApp Business sender.

## First Things To Try In Claude

Ask Claude:

```text
Save Rahul as whatsapp:+61411111111
```

Then:

```text
Send Rahul a WhatsApp saying "running 10 minutes late"
```

To check for replies:

```text
Sync recent WhatsApp messages and summarize anything new.
```

## What It Can Do Today

- Save local contact aliases.
- Send WhatsApp text messages through Twilio.
- Check recent inbound messages by polling Twilio.
- Keep a local SQLite message history.
- Keep audit records without message bodies or full phone numbers.

## What It Does Not Do Yet

- It does not send from your regular personal WhatsApp app.
- It does not send images, PDFs, or voice notes yet.
- It does not manage approved WhatsApp templates yet.
- It does not receive instant webhooks yet; it checks for messages when asked.

## Can Setup Be More Automated?

Partly, yes. The setup wizard already automates the local install, local settings file, and Claude config generation.

The remaining manual steps are outside this project:

- Creating or logging into a Twilio account.
- Joining or configuring the Twilio WhatsApp Sandbox.
- Opening Claude Desktop's config file and pasting the generated block.

A future version could make this easier with a small desktop installer, automatic Claude config editing, and a visual setup screen. For now, the wizard is the safest middle ground because it avoids silently changing Claude Desktop settings.

## For Technical Users

See [TECHNICAL_SETUP.md](TECHNICAL_SETUP.md) for manual setup, environment variables, test commands, and Claude Desktop configuration details.

See [SPEC.md](SPEC.md), [TASKS.md](TASKS.md), and [VERIFY.md](VERIFY.md) for the engineering plan and verification notes.
