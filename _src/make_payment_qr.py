"""Regenerate the payment QR images after changing the Venmo recipient or rates."""
import qrcode

from build import PRIVATE_PAY_OPTIONS, ROOT, venmo_payment_url, venmo_qr_image


if __name__ == "__main__":
    for key, _label, _duration, price in PRIVATE_PAY_OPTIONS:
        image = qrcode.make(venmo_payment_url(price), box_size=8, border=4)
        image.save(ROOT / venmo_qr_image(key))
