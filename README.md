# CS2 Cheat Detector Bot 🤖

![CS2](https://img.shields.io/badge/CS2-Compatible-orange)
![Python](https://img.shields.io/badge/Python-3.7+-blue)
![Telegram](https://img.shields.io/badge/Telegram-Bot-blue)
![License](https://img.shields.io/badge/License-MIT-green)

A sophisticated Telegram bot that analyzes Counter-Strike 2 (CS2) player profiles to detect potential cheaters using advanced statistical analysis from Leetify data.

## 🎯 What it does

This bot analyzes CS2 player statistics from **csst.at/leetify** and calculates a **cheat probability percentage** based on multiple suspicious indicators. It uses a weighted scoring system that focuses on the most reliable cheat detection metrics.

## 🔍 How it works

The bot scrapes and analyzes key performance metrics that are typically abnormal in cheating players:

### Primary Indicators (High Weight)

- **🎪 PREAIM** (50 pts max) - Pre-aiming angle detection
- **⚡ TIME TO DAMAGE** (45 pts max) - Reaction speed analysis
- **🎯 AIM** (35 pts max) - Aiming precision evaluation

### Secondary Indicators (Medium Weight)

- **💀 K/D Ratio** (25 pts max) - Kill/Death ratio analysis
- **🏆 Win Rate** (20 pts max) - Winning percentage evaluation
- **👥 Banned Teammates** (15 pts max) - Association with banned players

### Risk Classification

- **0-19%**: ✅ **CLEAN** - No suspicious indicators
- **20-39%**: 🟡 **CAUTION** - Some minor red flags
- **40-69%**: ⚠️ **SUSPICIOUS** - Multiple concerning metrics
- **70-100%**: 🚨 **HIGH RISK** - Strong cheat indicators

## 🚀 Features

- **Real-time Analysis**: Instant profile scanning and evaluation
- **Advanced Scoring**: Weighted algorithm focusing on most reliable indicators
- **Detailed Reports**: Comprehensive breakdown of suspicious metrics
- **Steam Integration**: Works with Steam profile URLs and IDs
- **User Friendly**: Simple Telegram interface with emoji indicators
- **Error Handling**: Robust error management and user feedback

## 📋 Requirements

- Python 3.7 or higher
- Telegram Bot Token
- Steam API Key
- Required Python packages (see Installation)

## 🛠️ Installation

1. **Clone the repository:**

```bash
git clone https://github.com/your-username/cs2-cheat-detector.git
cd cs2-cheat-detector
```

2. **Install required packages:**

```bash
pip install requests beautifulsoup4 pyTelegramBotAPI
```

3. **Configure API Keys:**

   - Get a Telegram Bot Token from [@BotFather](https://t.me/botfather)
   - Get a Steam API Key from [Steam Developer Portal](https://steamcommunity.com/dev/apikey)
   - Edit `app.py` and replace the tokens:

   ```python
   STEAM_API_KEY = "YOUR_STEAM_API_KEY"
   TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
   ```

4. **Run the bot:**

```bash
python app.py
```

## 📱 Usage

### Bot Commands

- `/start` - Welcome message and bot introduction
- `/help` - Detailed help and command list
- `/check <steam_profile_url>` - Analyze a Steam profile

### Supported URL Formats

- `https://steamcommunity.com/id/username`
- `https://steamcommunity.com/profiles/76561198...`

### Example Usage

```
/check https://steamcommunity.com/id/rusher
```

The bot will respond with:

- 📊 Cheat probability percentage
- 🎯 Risk classification
- 📈 Detailed statistics breakdown
- 🚨 Suspicious indicators (if any)
- 🔗 Direct link to full Leetify profile

## 🧠 Algorithm Details

### Weighted Scoring System

The bot uses a sophisticated weighted scoring algorithm where each metric contributes differently based on its reliability as a cheat indicator:

#### PREAIM Analysis (Most Important)

- `< 1.5°`: 50 points (100% aimbot indication)
- `< 3.0°`: 45 points (Clear aimbot)
- `< 5.0°`: 35 points (Highly suspicious)
- `< 8.0°`: 25 points (Suspicious)

#### Time to Damage Analysis

- `< 300ms`: 45 points (100% triggerbot indication)
- `< 380ms`: 40 points (Clear triggerbot)
- `< 430ms`: 30 points (Highly suspicious)
- `< 480ms`: 20 points (Suspicious)

#### AIM Analysis

- `> 99.5`: 35 points (Almost impossible naturally)
- `> 98`: 30 points (Suspiciously high)
- `> 96`: 25 points (Very high)

## 📊 Data Sources

- **Primary**: [csst.at](https://csst.at) - Leetify data aggregation
- **Steam API**: Profile resolution and validation
- **Web Scraping**: Real-time statistics extraction

## ⚠️ Disclaimers

- Results are **estimates** and should not be the sole determinant for cheat accusations
- The bot analyzes **statistical patterns** that may indicate cheating
- False positives can occur with exceptionally skilled players
- Always consider multiple factors when evaluating players

## 🐛 Troubleshooting

### Common Issues

**Bot doesn't respond:**

- Check if the Telegram token is correct
- Verify the bot is running (`python app.py`)
- Ensure internet connection is stable

**"Couldn't get statistics" error:**

- Player may not have CS2 matches in Leetify
- csst.at might be temporarily unavailable
- Profile might be private or have insufficient data

**Invalid URL error:**

- Use correct Steam profile URL format
- Ensure the profile exists and is public

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Rusher** - _Developer & Security Researcher_

- Website: [rusher.net.ar](https://rusher.net.ar)
- Telegram: [@rusher](https://t.me/rusher)

## 🙏 Acknowledgments

- **Leetify** for providing detailed CS2 statistics
- **csst.at** for data aggregation services
- **Telegram** for the bot platform
- **Steam** for the API services

## 📈 Version History

- **v1.0.0** - Initial release with basic cheat detection
- **v2.0.0** - Enhanced weighted scoring system
- **v2.1.0** - Added English translation and improved UI
- **v2.2.0** - Advanced algorithm with PREAIM and TIME TO DAMAGE analysis

---

⭐ If this project helped you, please consider giving it a star!

**Made with ❤️ by Rusher** | [rusher.net.ar](https://rusher.net.ar)
