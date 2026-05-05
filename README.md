# Spam Email Detection and Filtration using Machine Learning

A Python mini project that uses machine learning to detect and filter spam emails from your Gmail inbox. The application connects to Gmail via IMAP, fetches emails, classifies them using a trained Naive Bayes model, and displays them in separate Inbox and Spam sections.

## Features


- **Machine Learning Model**: Trained on SMS Spam Collection dataset using TF-IDF vectorization and Multinomial Naive Bayes
- **Gmail Integration**: Secure login using Gmail IMAP; app password may be required if direct login is blocked
- **Email Fetching**: Fetches latest emails from inbox (configurable number)
- **Spam Classification**: Predicts spam/ham with confidence scores
- **User Interface**: Desktop Tkinter UI with separate sections for Inbox and Spam
- **Bonus Features**: Refresh button, configurable email limit, spam highlighting, spam count

## Project Structure

```
spam-email-detector/
│
├── dataset/
│   └── SMSSpamCollection  # Downloaded dataset
│
├── model/
│   ├── spam_model.pkl     # Trained ML model
│   └── vectorizer.pkl     # TF-IDF vectorizer
│
├── setup.sh               # Setup script to install dependencies and create a virtual environment
├── train_model.py         # Script to train and save the model
├── email_filter_app.py    # Main desktop Tkinter application
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.7 or higher
- Gmail account with IMAP enabled
- App Password for Gmail (see below)

### 2. Gmail App Password Setup

If Gmail blocks direct IMAP login, you should generate an App Password:

1. Go to your Google Account settings
2. Enable 2-Step Verification if not already enabled
3. Go to Security > App passwords
4. Generate a new app password for "Mail"
5. Use this 16-character password in the application (not your regular password)

If direct login works, you can use your normal Gmail password instead. If it fails, switch to the app password.

**Important**: Keep your App Password secure and don't share it.

### 3. Install Dependencies

Run the included setup script to create a virtual environment and install Python dependencies:

```bash
./setup.sh
```

If you prefer a manual install, use:

```bash
pip install --user -r requirements.txt
```

If you encounter "externally managed environment" error, use:

```bash
python3 -m pip install --user -r requirements.txt
```

Or create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Install Tkinter on Linux

If `tkinter` is missing, install it with your package manager:

```bash
sudo apt update && sudo apt install python3-tk
```

For other distros, install the equivalent Tkinter system package, such as `python3-tkinter` on Fedora or `tk` on Arch.

### 4. Train the Machine Learning Model

Run the training script to download the dataset and train the model:

```bash
python train_model.py
```

This will:
- Download the SMS Spam Collection dataset
- Preprocess the text data
- Train a Naive Bayes classifier
- Display training accuracy
- Save the model and vectorizer to the `model/` directory

Expected output: Model accuracy around 98%

### 5. Run the Application

Start the desktop application:

```bash
python3 email_filter_app.py
```

If `tkinter` is not available, install it using your system package manager before running the app.

### 6. Usage

1. Enter your Gmail address and password
2. Set the number of emails to fetch (default: 20)
3. Click "Login and Scan"
4. View your emails in the Inbox and Spam sections
5. Use the "Refresh Inbox" button to clear the current display and start again

## Technical Details

- **Dataset**: SMS Spam Collection from UCI Machine Learning Repository
- **Preprocessing**: Lowercasing, punctuation removal, stopword filtering using NLTK
- **Feature Extraction**: TF-IDF vectorization with max 5000 features
- **Model**: Multinomial Naive Bayes classifier
- **Email Access**: IMAP protocol with SSL encryption
- **UI Framework**: Tkinter for desktop interface

## Security Notes

- App Passwords are specific to this application and can be revoked anytime
- No passwords are stored permanently in the application
- All communication with Gmail is encrypted via SSL
- The model processes email content locally on your machine

## Troubleshooting

- **Login fails**: Ensure IMAP is enabled in Gmail settings and App Password is correct
- **No emails fetched**: Check internet connection and Gmail credentials
- **Model not found**: Run `train_model.py` first to generate the model files
- **Import errors**: Install all dependencies from `requirements.txt`

## Future Improvements

- Support for other email providers
- Custom model training on user data
- Email move/delete functionality
- Advanced preprocessing techniques
- Real-time email monitoring

## License

This project is for educational purposes. Ensure compliance with Gmail's terms of service when using IMAP access.