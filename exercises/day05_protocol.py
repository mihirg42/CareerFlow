from typing import Protocol


class NotificationSender(Protocol):
    def send(self) -> str: ...


class EmailSender:
    def send(self) -> str:
        return "Email sent!"


class SMSSender:
    def send(self) -> str:
        return "SMS sent!"


def send_notification(sender: NotificationSender) -> None:
    print(sender.send())


send_notification(EmailSender())
send_notification(SMSSender())
