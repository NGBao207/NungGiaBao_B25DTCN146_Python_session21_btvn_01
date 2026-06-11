"""
Ứng dụng giả lập Ví MoMo - Giao diện dòng lệnh (CLI)
Mô phỏng ví điện tử MoMo với các chức năng nạp tiền, chuyển tiền và xem log.
"""

import logging
import os
import re

# Cấu hình Logging

LOG_FILE = "momo_transactions.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


# Ngoại lệ tùy chỉnh

class InvalidAmountError(Exception):
    """Xảy ra khi số tiền giao dịch bằng 0 hoặc âm."""


class InsufficientBalanceError(Exception):
    """Xảy ra khi số dư ví không đủ để thực hiện chuyển tiền."""


# Các Class cốt lõi

class Wallet:
    """
    Đại diện cho ví điện tử MoMo với chức năng nạp và chuyển tiền.

    Thuộc tính:
        balance (int): Số dư hiện tại của ví, đơn vị VNĐ.
    """

    def __init__(self) -> None:
        """Khởi tạo ví với số dư ban đầu bằng 0."""
        self.balance: int = 0

    def deposit(self, amount: int) -> None:
        """
        Nạp tiền vào ví.

        Tham số:
            amount (int): Số tiền cần nạp, đơn vị VNĐ. Phải > 0.

        Ngoại lệ:
            InvalidAmountError: Nếu số tiền bằng 0 hoặc âm.
        """
        if amount <= 0:
            logger.error(
                "InvalidAmountError: Attempted to process %d VND.", amount
            )
            raise InvalidAmountError(
                "Số tiền giao dịch phải lớn hơn 0."
            )

        self.balance += amount
        logger.info(
            "Deposit successful: +%d VND. Current Balance: %d",
            amount,
            self.balance,
        )

    def transfer(self, amount: int, recipient_phone: str) -> None:
        """
        Chuyển tiền từ ví đến người nhận.

        Tham số:
            amount (int): Số tiền cần chuyển, đơn vị VNĐ. Phải > 0.
            recipient_phone (str): Số điện thoại người nhận, gồm 10 chữ số.

        Ngoại lệ:
            InvalidAmountError: Nếu số tiền bằng 0 hoặc âm.
            InsufficientBalanceError: Nếu số dư nhỏ hơn số tiền cần chuyển.
        """
        if amount <= 0:
            logger.error(
                "InvalidAmountError: Attempted to process %d VND.", amount
            )
            raise InvalidAmountError(
                "Số tiền giao dịch phải lớn hơn 0."
            )

        if amount > self.balance:
            logger.error(
                "InsufficientBalanceError: Attempted to transfer %d VND "
                "with balance %d VND.",
                amount,
                self.balance,
            )
            raise InsufficientBalanceError(
                "Giao dịch thất bại: Số dư của bạn không đủ."
            )

        if amount >= 10_000_000:
            logger.warning(
                "High value transaction detected: %d VND to %s",
                amount,
                recipient_phone,
            )

        self.balance -= amount
        logger.info(
            "Transfer successful: -%d VND to %s. Current Balance: %d",
            amount,
            recipient_phone,
            self.balance,
        )

    def get_balance(self) -> int:
        """
        Trả về số dư hiện tại của ví.

        Trả về:
            int: Số dư hiện tại, đơn vị VNĐ.
        """
        return self.balance


class TransactionLogger:
    """
    Lớp tiện ích để đọc file log giao dịch của hệ thống.
    """

    def __init__(self, log_file: str = LOG_FILE) -> None:
        """
        Khởi tạo với đường dẫn đến file log.

        Tham số:
            log_file (str): Đường dẫn đến file log.
        """
        self.log_file = log_file

    def get_recent_events(self, count: int = 5) -> list[str]:
        """
        Lấy các dòng log gần nhất trong hệ thống.

        Tham số:
            count (int): Số dòng log cần lấy. Mặc định là 5.

        Trả về:
            list[str]: Danh sách các dòng log gần nhất (đã xử lý khoảng trắng).

        Ngoại lệ:
            FileNotFoundError: Nếu file log chưa tồn tại.
        """
        if not os.path.exists(self.log_file):
            raise FileNotFoundError(
                "Chưa có lịch sử giao dịch nào trong hệ thống."
            )

        with open(self.log_file, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]

        return lines[-count:]


# Giao diện người dùng / Hàm nhập liệu

def display_menu() -> None:
    """In menu chính của ứng dụng CLI ra màn hình."""
    print("\n========== VÍ MOMO GIẢ LẬP ==========")
    print("1. Nạp tiền vào ví")
    print("2. Chuyển tiền")
    print("3. Xem lịch sử hệ thống")
    print("4. Xem số dư tài khoản")
    print("5. Thoát chương trình")
    print("===============================================")


def prompt_amount(prompt_text: str) -> int:
    """
    Yêu cầu người dùng nhập số tiền cho đến khi nhập đúng định dạng số nguyên.

    Tham số:
        prompt_text (str): Nội dung hiển thị khi yêu cầu nhập liệu.

    Trả về:
        int: Số tiền hợp lệ mà người dùng đã nhập.
    """
    while True:
        raw = input(prompt_text).strip()
        try:
            return int(raw)
        except ValueError:
            logger.error(
                "ValueError: Invalid numeric input for deposit."
            )
            print("Lỗi: Vui lòng nhập số tiền hợp lệ.")


def prompt_phone() -> str:
    """
    Yêu cầu người dùng nhập số điện thoại cho đến khi đúng định dạng 10 số.

    Trả về:
        str: Chuỗi số điện thoại hợp lệ gồm đúng 10 chữ số.
    """
    pattern = re.compile(r"^\d{10}$")
    while True:
        phone = input("Nhập số điện thoại người nhận: ").strip()
        if pattern.match(phone):
            return phone
        print("Lỗi: Số điện thoại phải gồm đúng 10 chữ số.")


# Các hàm xử lý chức năng

def handle_deposit(wallet: Wallet) -> None:
    """
    Xử lý luồng nạp tiền: yêu cầu nhập số tiền và cập nhật số dư ví.

    Tham số:
        wallet (Wallet): Đối tượng ví đang hoạt động.
    """
    print("\n--- NẠP TIỀN VÀO VÍ ---")
    amount = prompt_amount("Nhập số tiền cần nạp: ")
    try:
        wallet.deposit(amount)
        print(
            f"Nạp tiền thành công: +{amount:,} VND\n"
            f"Số dư hiện tại: {wallet.get_balance():,} VND"
        )
    except InvalidAmountError as exc:
        print(f"Lỗi: {exc}")


def handle_transfer(wallet: Wallet) -> None:
    """
    Xử lý luồng chuyển tiền: yêu cầu nhập SĐT, số tiền rồi thực hiện giao dịch.

    Tham số:
        wallet (Wallet): Đối tượng ví đang hoạt động.
    """
    print("\n--- CHUYỂN TIỀN ---")
    phone = prompt_phone()
    amount = prompt_amount("Nhập số tiền cần chuyển: ")
    try:
        wallet.transfer(amount, phone)
        print(
            f"Chuyển tiền thành công tới số điện thoại {phone}.\n"
            f"Số tiền đã chuyển: {amount:,} VND\n"
            f"Số dư còn lại: {wallet.get_balance():,} VND"
        )
    except InvalidAmountError as exc:
        print(f"Lỗi: {exc}")
    except InsufficientBalanceError as exc:
        print(f"{exc}\nSố dư hiện tại: {wallet.get_balance():,} VND")


def handle_view_logs() -> None:
    """Hiển thị 5 sự kiện gần nhất trong file log hệ thống."""
    print("\n--- 5 SỰ KIỆN GẦN NHẤT TRONG HỆ THỐNG ---")
    reader = TransactionLogger()
    try:
        events = reader.get_recent_events(5)
        for idx, line in enumerate(events, start=1):
            print(f"{idx}. {line}")
    except FileNotFoundError as exc:
        print(exc)


def handle_check_balance(wallet: Wallet) -> None:
    """
    Hiển thị số dư hiện tại và ghi log sự kiện kiểm tra số dư.

    Tham số:
        wallet (Wallet): Đối tượng ví đang hoạt động.
    """
    print("\n--- SỐ DƯ VÍ MOMO ---")
    balance = wallet.get_balance()
    print(f"Số dư hiện tại: {balance:,} VND")
    logger.info("Balance checked. Current Balance: %d", balance)


def handle_exit() -> None:
    """Ghi log tắt hệ thống và hiển thị thông báo tạm biệt."""
    logger.info("System shutdown.")
    print("Cảm ơn bạn đã sử dụng dịch vụ.")


# Điểm khởi chạy chương trình

def run() -> None:
    """
    Vòng lặp chính của ứng dụng CLI Ví MoMo.
    Hiển thị menu và điều hướng đến các hàm xử lý tương ứng
    cho đến khi người dùng chọn thoát.
    """
    wallet = Wallet()

    handlers = {
        "1": lambda: handle_deposit(wallet),
        "2": lambda: handle_transfer(wallet),
        "3": handle_view_logs,
        "4": lambda: handle_check_balance(wallet),
    }

    while True:
        display_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice in handlers:
            handlers[choice]()
        elif choice == "5":
            handle_exit()
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.")


if __name__ == "__main__":
    run()