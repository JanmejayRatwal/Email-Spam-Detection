import imaplib
import email
from email.header import decode_header
import pickle
import re
import nltk
from nltk.corpus import stopwords
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from functools import lru_cache


nltk.download('stopwords', quiet=True)

@lru_cache(maxsize=1)
def load_model():
    with open('model/spam_model.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('model/vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
    return model, vectorizer


def preprocess_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    stop_words = set(stopwords.words('english'))
    words = text.split()
    words = [word for word in words if word not in stop_words]
    return ' '.join(words)


def decode_subject(subject_header):
    if not subject_header:
        return ''
    decoded_parts = decode_header(subject_header)
    decoded_string = ''
    for part, encoding in decoded_parts:
        if isinstance(part, bytes):
            decoded_string += part.decode(encoding or 'utf-8', errors='replace')
        else:
            decoded_string += part
    return decoded_string


def fetch_emails(email_user, email_pass, num_emails=20):
    try:
        mail = imaplib.IMAP4_SSL('imap.gmail.com')
        mail.login(email_user, email_pass)
        mail.select('INBOX')

        status, messages = mail.select('INBOX')
        total_emails = int(messages[0])

        start = max(1, total_emails - num_emails + 1)
        emails = []
        for i in range(start, total_emails + 1):
            status, msg_data = mail.fetch(str(i), '(RFC822)')
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject = decode_subject(msg.get('Subject', ''))
                    sender = msg.get('From', '')
                    body = ''
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == 'text/plain' and part.get_payload(decode=True) is not None:
                                charset = part.get_content_charset() or 'utf-8'
                                body = part.get_payload(decode=True).decode(charset, errors='replace')
                                break
                    else:
                        payload = msg.get_payload(decode=True)
                        if payload is not None:
                            charset = msg.get_content_charset() or 'utf-8'
                            body = payload.decode(charset, errors='replace')
                    emails.append({
                        'sender': sender,
                        'subject': subject,
                        'body': body
                    })
        mail.logout()
        return emails
    except Exception as e:
        raise RuntimeError(f"Error fetching emails: {e}") from e


def classify_emails(emails, model, vectorizer):
    classified = []
    for email_data in emails:
        processed_body = preprocess_text(email_data['body'])
        vectorized = vectorizer.transform([processed_body])
        prediction = model.predict(vectorized)[0]
        prob = model.predict_proba(vectorized)[0]
        confidence = max(prob) * 100
        label = 'Spam' if prediction == 1 else 'Ham'
        classified.append({
            'sender': email_data['sender'],
            'subject': email_data['subject'],
            'prediction': label,
            'confidence': confidence
        })
    return classified

class EmailFilterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Spam Email Detection and Filtration')
        self.geometry('1000x700')
        self.resizable(True, True)

        self.model, self.vectorizer = load_model()
        self.create_widgets()

    def create_widgets(self):
        header = ttk.Label(self, text='Spam Email Detection and Filtration', font=('Arial', 18, 'bold'))
        header.pack(padx=10, pady=10)

        info = ttk.Label(self, text='Enter your Gmail credentials and fetch emails directly from your inbox.', wraplength=900)
        info.pack(padx=10)

        form_frame = ttk.Frame(self)
        form_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(form_frame, text='Gmail Address:').grid(row=0, column=0, sticky='w', pady=4)
        self.email_entry = ttk.Entry(form_frame, width=50)
        self.email_entry.grid(row=0, column=1, sticky='w', pady=4)

        ttk.Label(form_frame, text='Password:').grid(row=1, column=0, sticky='w', pady=4)
        self.password_entry = ttk.Entry(form_frame, width=50, show='*')
        self.password_entry.grid(row=1, column=1, sticky='w', pady=4)

        ttk.Label(form_frame, text='Number of Emails:').grid(row=2, column=0, sticky='w', pady=4)
        self.email_count = tk.IntVar(value=20)
        self.count_spinbox = ttk.Spinbox(form_frame, from_=1, to=100, textvariable=self.email_count, width=10)
        self.count_spinbox.grid(row=2, column=1, sticky='w', pady=4)

        note = ttk.Label(form_frame, text='Note: Gmail may require an app password for IMAP access. Try normal password first.', foreground='gray')
        note.grid(row=3, column=0, columnspan=2, sticky='w', pady=(0, 8))

        self.login_button = ttk.Button(form_frame, text='Login and Scan', command=self.on_login)
        self.login_button.grid(row=4, column=0, columnspan=2, pady=8)

        self.status_label = ttk.Label(self, text='', foreground='blue')
        self.status_label.pack(padx=10, pady=4)

        result_frame = ttk.Frame(self)
        result_frame.pack(fill='both', expand=True, padx=10, pady=10)

        inbox_frame = ttk.LabelFrame(result_frame, text='Inbox (Ham)')
        inbox_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        self.inbox_text = ScrolledText(inbox_frame, wrap='word', state='disabled')
        self.inbox_text.pack(fill='both', expand=True)

        spam_frame = ttk.LabelFrame(result_frame, text='Spam')
        spam_frame.pack(side='left', fill='both', expand=True, padx=(5, 0))
        self.spam_text = ScrolledText(spam_frame, wrap='word', state='disabled')
        self.spam_text.pack(fill='both', expand=True)

        bottom_frame = ttk.Frame(self)
        bottom_frame.pack(fill='x', padx=10, pady=(0, 10))

        self.summary_label = ttk.Label(bottom_frame, text='')
        self.summary_label.pack(side='left')

        self.refresh_button = ttk.Button(bottom_frame, text='Refresh Inbox', command=self.clear_results)
        self.refresh_button.pack(side='right')

    def on_login(self):
        email_user = self.email_entry.get().strip()
        email_pass = self.password_entry.get().strip()
        num_emails = self.email_count.get()

        if not email_user or not email_pass:
            messagebox.showwarning('Missing credentials', 'Please enter both Gmail address and password.')
            return

        self.status_label.config(text='Fetching and analyzing emails...')
        self.login_button.config(state='disabled')
        self.update_idletasks()

        try:
            emails = fetch_emails(email_user, email_pass, num_emails)
            if not emails:
                raise RuntimeError('No emails fetched. Check credentials or try again.')

            classified_emails = classify_emails(emails, self.model, self.vectorizer)
            self.display_results(classified_emails)
            self.summary_label.config(text=f'Scanned {len(classified_emails)} emails.')
            self.status_label.config(text='Finished scanning emails.')
        except Exception as exc:
            messagebox.showerror('Email Fetch Error', str(exc))
            self.status_label.config(text='Failed to fetch emails.')
        finally:
            self.login_button.config(state='normal')

    def display_results(self, classified_emails):
        ham_emails = [e for e in classified_emails if e['prediction'] == 'Ham']
        spam_emails = [e for e in classified_emails if e['prediction'] == 'Spam']

        self._set_text(self.inbox_text, ham_emails)
        self._set_text(self.spam_text, spam_emails)
        self.summary_label.config(text=f'Found {len(spam_emails)} spam emails out of {len(classified_emails)}.')

    def _set_text(self, widget, emails):
        widget.config(state='normal')
        widget.delete('1.0', tk.END)
        if not emails:
            widget.insert(tk.END, 'No emails to display.')
        else:
            for item in emails:
                widget.insert(tk.END, f"From: {item['sender']}\n")
                widget.insert(tk.END, f"Subject: {item['subject']}\n")
                widget.insert(tk.END, f"Prediction: {item['prediction']} ({item['confidence']:.2f}%)\n")
                widget.insert(tk.END, '-' * 80 + '\n')
        widget.config(state='disabled')

    def clear_results(self):
        self._set_text(self.inbox_text, [])
        self._set_text(self.spam_text, [])
        self.summary_label.config(text='')
        self.status_label.config(text='')

if __name__ == '__main__':
    app = EmailFilterApp()
    app.mainloop()
