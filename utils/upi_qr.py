"""Utility to generate UPI payment QR codes"""
import qrcode
from io import BytesIO
import base64


def generate_upi_qr(upi_id, amount, payee_name, transaction_note="Payment"):
    """
    Generate UPI payment QR code
    
    Args:
        upi_id: UPI ID or phone number (e.g., 9876543210@paytm)
        amount: Payment amount in INR
        payee_name: Name of the payee
        transaction_note: Transaction description
    
    Returns:
        Base64 encoded image string
    """
    # UPI payment URL format
    # Format: upi://pay?pa=<UPI_ID>&pn=<NAME>&am=<AMOUNT>&cu=INR&tn=<NOTE>
    upi_url = f"upi://pay?pa={upi_id}&pn={payee_name}&am={amount:.2f}&cu=INR&tn={transaction_note}"
    
    # Generate QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(upi_url)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return f"data:image/png;base64,{img_str}"
