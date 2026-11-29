from typing import Protocol


class NotificationSender(Protocol):
    def send(self) -> str: ...


class EmailSender:
    def send(self) -> str:
        return "Email sent!"


class SMSSender:
    def send(self) -> str:
        return "SMS sent!"


def fun(sender: NotificationSender) -> None:
    print(sender.send())


fun(EmailSender())
fun(SMSSender())
