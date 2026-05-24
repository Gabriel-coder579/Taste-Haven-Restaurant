let cart = [];
let totalWithTax = 0;

// Selecting elements
const cartCount = document.getElementById('cart-count');

// Use relative URLs to prevent issues between localhost and Render
const FLASK_BOOKING_URL = '/api/bookings';

// --- CART MANAGEMENT ---
// Handling adding items to cart
document.querySelectorAll('.add-to-cart').forEach((button) => {
    button.addEventListener('click', () => {
        const card = button.closest('.product-card');
        const name = card.querySelector('.product-name').innerText;
        const price = parseFloat(card.querySelector('.price-badge').innerText.replace('$', ''));

        const tax = price * 0.15;
        const total = price + tax;

        // Add item object to cart array
        cart.push({ itemName: name, basePrice: price, taxAmount: tax, total: total });
        
        // Update the visual badge number
        cartCount.innerText = cart.length;

        // Visual feedback on button click
        button.innerText = 'Added! ✅';
        button.classList.replace('btn-danger', 'btn-success');
        
        setTimeout(() => {
            button.innerText = 'Add to Cart';
            button.classList.replace('btn-success', 'btn-danger');
        }, 1000);
    });
});

// Refresh the cart modal view dynamically
function showCart() {
    const list = document.getElementById('cart-items-list');
    list.innerHTML = cart.length === 0 ? '<li class="list-group-item text-center">Your cart is empty!</li>' : '';
    
    let subtotal = 0;
    let totalTax = 0;

    // Build the list of items
    cart.forEach((item, index) => {
        subtotal += item.basePrice;
        totalTax += item.taxAmount;

        const li = document.createElement('li');
        li.className = "list-group-item d-flex justify-content-between align-items-center";
        li.innerHTML = `
            <div>
                <strong>${item.itemName}</strong><br>
                <small class="text-muted">Tax: $${item.taxAmount.toFixed(2)}</small>
            </div>
            <div>
                <span class="me-2">$${item.basePrice.toFixed(2)}</span>
                <button class="btn btn-sm btn-outline-danger" onclick="removeFromCart(${index})">&times;</button>
            </div>`;
        list.appendChild(li);
    });

    // Update totals
    document.getElementById('cart-subtotal').innerText = `$${subtotal.toFixed(2)}`;
    document.getElementById('cart-tax').innerText = `$${totalTax.toFixed(2)}`;
    document.getElementById('cart-total').innerText = `$${(subtotal + totalTax).toFixed(2)}`;
}

// Removing item from cart
function removeFromCart(index) {
    cart.splice(index, 1);
    cartCount.innerText = cart.length;
    showCart();
}

// --- BOOKING LOGIC ---
// Sending Booking to Backend
async function confirmBooking() {
    const data = {
        name: document.getElementById('bookingName').value,
        datetime: document.getElementById('bookingDateTime').value,
        guests: document.getElementById('bookingGuests').value
    };

    if (!data.name || !data.datetime || !data.guests) return alert("Please fill out all booking details!");

    try {
        const response = await fetch(FLASK_BOOKING_URL, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            alert("Table reserved successfully!");
            location.reload();
        }
    } catch (err) { alert("Server is currently down."); }
}

// --- NEW PAYMENT REDIRECT LOGIC ---
function proceedToPayment() {
    if (cart.length === 0) return alert("Your cart is empty!");
    
    // Check if table number is provided
    const tableNum = document.getElementById('tableNumber').value;
    if (!tableNum) return alert("Please enter your table number so we know where to deliver your food!");

    // Calculate final totals
    let subtotal = 0;
    let totalTax = 0;
    cart.forEach(item => {
        subtotal += item.basePrice;
        totalTax += item.taxAmount;
    });
    const finalTotal = subtotal + totalTax;

    // Bundle order data to send to the payment page via LocalStorage
    const orderData = {
        items: cart,
        table: tableNum,
        total: finalTotal.toFixed(2)
    };
    
    // Save to browser memory
    localStorage.setItem('pendingOrder', JSON.stringify(orderData));

    // Redirect user to the new payment HTML file
    window.location.href = 'payment.html';
}