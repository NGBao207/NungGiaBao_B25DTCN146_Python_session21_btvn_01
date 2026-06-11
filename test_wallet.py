
import unittest

from momo_wallet import (
    InvalidAmountError,
    InsufficientBalanceError,
    Wallet,
)


class TestWallet(unittest.TestCase):
    """Bộ kiểm thử cho class Wallet."""

    def setUp(self) -> None:
        """Tạo một đối tượng Wallet mới trước mỗi test case."""
        self.wallet = Wallet()

    # ── Nạp tiền ───

    def test_deposit_success(self) -> None:
        """Nạp số tiền hợp lệ phải làm tăng số dư trong ví."""
        self.wallet.deposit(500_000)
        self.assertEqual(self.wallet.get_balance(), 500_000)

    def test_deposit_multiple_times(self) -> None:
        """Nhiều lần nạp tiền liên tiếp phải cộng dồn đúng vào số dư."""
        self.wallet.deposit(200_000)
        self.wallet.deposit(300_000)
        self.assertEqual(self.wallet.get_balance(), 500_000)

    def test_invalid_amount_negative_deposit(self) -> None:
        """Nạp số tiền âm phải raise InvalidAmountError."""
        with self.assertRaises(InvalidAmountError):
            self.wallet.deposit(-100_000)

    def test_invalid_amount_zero_deposit(self) -> None:
        """Nạp số tiền bằng 0 phải raise InvalidAmountError."""
        with self.assertRaises(InvalidAmountError):
            self.wallet.deposit(0)

    def test_deposit_does_not_change_balance_on_error(self) -> None:
        """Số dư phải giữ nguyên khi lệnh nạp tiền thất bại."""
        try:
            self.wallet.deposit(-1)
        except InvalidAmountError:
            pass
        self.assertEqual(self.wallet.get_balance(), 0)

    # ── Chuyển tiền ──

    def test_transfer_success(self) -> None:
        """Chuyển tiền hợp lệ phải trừ đúng số tiền khỏi số dư."""
        self.wallet.deposit(500_000)
        self.wallet.transfer(200_000, "0987654321")
        self.assertEqual(self.wallet.get_balance(), 300_000)

    def test_transfer_insufficient_balance(self) -> None:
        """
        Chuyển số tiền lớn hơn số dư hiện có phải raise
        InsufficientBalanceError.
        """
        self.wallet.deposit(300_000)
        with self.assertRaises(InsufficientBalanceError):
            self.wallet.transfer(500_000, "0987654321")

    def test_transfer_does_not_change_balance_on_insufficient_funds(
        self,
    ) -> None:
        """Số dư phải giữ nguyên khi lệnh chuyển tiền thất bại."""
        self.wallet.deposit(300_000)
        try:
            self.wallet.transfer(500_000, "0987654321")
        except InsufficientBalanceError:
            pass
        self.assertEqual(self.wallet.get_balance(), 300_000)

    def test_invalid_amount_negative_transfer(self) -> None:
        """Chuyển số tiền âm phải raise InvalidAmountError."""
        self.wallet.deposit(500_000)
        with self.assertRaises(InvalidAmountError):
            self.wallet.transfer(-50_000, "0987654321")

    def test_invalid_amount_zero_transfer(self) -> None:
        """Chuyển số tiền bằng 0 phải raise InvalidAmountError."""
        self.wallet.deposit(500_000)
        with self.assertRaises(InvalidAmountError):
            self.wallet.transfer(0, "0987654321")

    def test_transfer_exact_balance(self) -> None:
        """Chuyển đúng bằng số dư hiện có phải thành công và để lại 0 VND."""
        self.wallet.deposit(500_000)
        self.wallet.transfer(500_000, "0912345678")
        self.assertEqual(self.wallet.get_balance(), 0)

    # ── Số dư ──

    def test_initial_balance_is_zero(self) -> None:
        """Ví mới khởi tạo phải có số dư bằng 0."""
        self.assertEqual(self.wallet.get_balance(), 0)


if __name__ == "__main__":
    unittest.main()