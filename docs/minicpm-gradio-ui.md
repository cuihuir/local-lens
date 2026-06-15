# MiniCPM Gradio UI

Run the local image UI with:

```bash
cd /home/tope/project/local_mo
venv-tf/bin/python web_ui.py
```

Open:

```text
http://127.0.0.1:7860
```

The server listens on `0.0.0.0:7860` by default, so other devices on the LAN can open it with this machine's LAN IP, for example:

```text
http://<this-machine-lan-ip>:7860
```

Override the bind address when needed:

```bash
MINICPM_UI_HOST=127.0.0.1 venv-tf/bin/python web_ui.py
```

The UI supports three modes:

- `Describe image`: detailed visual description.
- `OCR`: extracts text from the uploaded image.
- `Ask question`: answers the question typed in the prompt box.

The model loads lazily on the first request, so the page starts quickly and GPU memory is used only after an image task is submitted.

## Systemd Autostart

The UI is also installed as a systemd user service:

- Service: `minicpm-vision-ui.service`
- Unit file: `/home/tope/.config/systemd/user/minicpm-vision-ui.service`
- Bind address: `0.0.0.0:7860`

Useful commands:

```bash
systemctl --user status minicpm-vision-ui.service --no-pager
systemctl --user restart minicpm-vision-ui.service
journalctl --user -u minicpm-vision-ui.service -f
```

User linger is enabled, so the service can start at boot without waiting for an interactive login.
