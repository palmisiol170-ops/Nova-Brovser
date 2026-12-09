# Nova Browser

**Nova Browser** is a lightweight, privacy-focused desktop web browser built from scratch in Python (`PyQt6-WebEngine`) on top of the Chromium engine for Linux.

## Key Features
- **Chromium Engine:** Fast web browsing with multi-tab support and safe file downloads.
- **Built-in VPN (Tor SOCKS5):** One-click toggle to route traffic through an encrypted Tor tunnel and hide your real IP address and location.
- **MaxShield Privacy:** Automatic blocking of ads and trackers, HTTPS enforcement, and `DNT` / `Sec-GPC` privacy headers.
- **Emergency Mode (`TRYB AWARYJNY`):** Instant lockdown mode that clears cookies/cache, activates Tor VPN, blocks pop-ups, disables local storage, and switches to a pure black theme.
- **Custom Start Page:** Clean local start page with a live clock, DuckDuckGo search, and a custom HD beach & plane wallpaper.

## Installation & Run (Linux Mint / Ubuntu)

1. Install required dependencies:
```bash
sudo apt update
sudo apt install -y python3-pyqt6 python3-pyqt6.qtwebengine tor fonts-lato
sudo systemctl enable --now tor
```

2. Clone the repository and start Nova Browser:
```bash
git clone https://github.com
cd Nova-Brovser
python3 nova_browser.py
```

## License
Open-source project created for **Nova OS**.
