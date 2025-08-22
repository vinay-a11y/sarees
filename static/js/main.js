// Global variables
const cart = JSON.parse(localStorage.getItem("cart")) || []
const currentUser = null

// Initialize app
document.addEventListener("DOMContentLoaded", () => {
  updateCartCount()
  checkAuthStatus()
  initializeNavigation()
  initializeProfileDropdown()
})

// Navigation functionality
function initializeNavigation() {
  const hamburger = document.querySelector(".hamburger")
  const navMenu = document.querySelector(".nav-menu")

  if (hamburger && navMenu) {
    hamburger.addEventListener("click", () => {
      navMenu.classList.toggle("active")
    })

    // Close menu when clicking on a link
    document.querySelectorAll(".nav-menu a").forEach((link) => {
      link.addEventListener("click", () => {
        navMenu.classList.remove("active")
      })
    })
  }
}

function initializeProfileDropdown() {
  const profileDropdown = document.querySelector(".profile-dropdown")
  const profileTrigger = document.querySelector(".profile-trigger")

  if (profileTrigger && profileDropdown) {
    profileTrigger.addEventListener("click", (e) => {
      e.stopPropagation()
      profileDropdown.classList.toggle("active")

      // Close other dropdowns if any
      document.querySelectorAll(".profile-dropdown").forEach((dropdown) => {
        if (dropdown !== profileDropdown) {
          dropdown.classList.remove("active")
        }
      })
    })

    // Close dropdown when clicking outside
    document.addEventListener("click", (e) => {
      if (!profileDropdown.contains(e.target)) {
        profileDropdown.classList.remove("active")
      }
    })

    // Prevent dropdown from closing when clicking inside
    const dropdownMenu = profileDropdown.querySelector(".dropdown-menu")
    if (dropdownMenu) {
      dropdownMenu.addEventListener("click", (e) => {
        e.stopPropagation()
      })
    }
  }
}

// Cart functionality
function getCart() {
  return JSON.parse(localStorage.getItem("cart")) || []
}

function saveCart(cartData) {
  localStorage.setItem("cart", JSON.stringify(cartData))
}

function addToCart(id, name, price, imageUrl) {
  const cart = getCart()
  const existingItem = cart.find((item) => item.id === id)

  if (existingItem) {
    existingItem.quantity += 1
  } else {
    cart.push({
      id: id,
      name: name,
      price: price,
      image_url: imageUrl,
      quantity: 1,
    })
  }

  saveCart(cart)
  updateCartCount()
  showNotification("Item added to cart!")
}

function updateCartCount() {
  const cart = getCart()
  const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0)
  const cartCountElement = document.getElementById("cart-count")
  if (cartCountElement) {
    cartCountElement.textContent = totalItems
  }
}

function checkAuthStatus() {
  const authMenu = document.getElementById("auth-menu")
  if (authMenu) {
    const userData = localStorage.getItem("currentUser")
    if (userData) {
      const user = JSON.parse(userData)
      updateAuthMenu(user.username, user.role, user.email)
    }
  }
}

function updateAuthMenu(username, role, email = "") {
  const authMenu = document.getElementById("auth-menu")
  if (authMenu) {
    // Hide login link
    const loginLink = authMenu.querySelector(".login-link")
    if (loginLink) {
      loginLink.style.display = "none"
    }

    // Show profile dropdown
    const profileDropdown = authMenu.querySelector(".profile-dropdown")
    if (profileDropdown) {
      profileDropdown.style.display = "block"

      // Update user info
      const profileName = profileDropdown.querySelector(".profile-name")
      const userName = profileDropdown.querySelector(".user-name")
      const userEmail = profileDropdown.querySelector(".user-email")

      if (profileName) profileName.textContent = username
      if (userName) userName.textContent = username
      if (userEmail) userEmail.textContent = email || `${username.toLowerCase()}@example.com`

      // Show/hide admin panel link
      const adminLink = profileDropdown.querySelector(".admin-only")
      if (adminLink) {
        adminLink.style.display = role === "admin" ? "block" : "none"
      }
    }
  }

  // Store user info
  localStorage.setItem("currentUser", JSON.stringify({ username, role, email }))
}

function isLoggedIn() {
  return localStorage.getItem("currentUser") !== null
}

async function logout() {
  try {
    // Close dropdown first
    const profileDropdown = document.querySelector(".profile-dropdown")
    if (profileDropdown) {
      profileDropdown.classList.remove("active")
    }

    const response = await fetch("/api/logout", {
      method: "POST",
    })

    if (response.ok) {
      localStorage.removeItem("currentUser")
      showNotification("Logged out successfully")

      // Reset auth menu to login state
      const authMenu = document.getElementById("auth-menu")
      if (authMenu) {
        const loginLink = authMenu.querySelector(".login-link")
        const profileDropdown = authMenu.querySelector(".profile-dropdown")

        if (loginLink) loginLink.style.display = "block"
        if (profileDropdown) profileDropdown.style.display = "none"
      }

      // Redirect after a short delay
      setTimeout(() => {
        window.location.href = "/"
      }, 1000)
    }
  } catch (error) {
    console.error("Logout error:", error)
    // Clear local storage anyway
    localStorage.removeItem("currentUser")
    window.location.href = "/"
  }
}

// Notification system
function showNotification(message, type = "success") {
  // Remove existing notification
  const existingNotification = document.querySelector(".notification")
  if (existingNotification) {
    existingNotification.remove()
  }

  // Create new notification
  const notification = document.createElement("div")
  notification.className = `notification ${type}`
  notification.textContent = message

  document.body.appendChild(notification)

  // Show notification
  setTimeout(() => {
    notification.classList.add("show")
  }, 100)

  // Hide notification after 3 seconds
  setTimeout(() => {
    notification.classList.remove("show")
    setTimeout(() => {
      notification.remove()
    }, 300)
  }, 3000)
}

// Utility functions
function formatPrice(price) {
  return `₹${price.toLocaleString()}`
}

function formatDate(dateString) {
  const date = new Date(dateString)
  return date.toLocaleDateString("en-IN", {
    year: "numeric",
    month: "long",
    day: "numeric",
  })
}

// Close modals when clicking outside
window.addEventListener("click", (event) => {
  const modals = document.querySelectorAll(".modal")
  modals.forEach((modal) => {
    if (event.target === modal) {
      modal.style.display = "none"
    }
  })
})

// Handle form submissions with loading states
function handleFormSubmission(form, submitHandler) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault()

    const submitButton = form.querySelector('button[type="submit"]')
    const originalText = submitButton.textContent

    // Show loading state
    submitButton.textContent = "Loading..."
    submitButton.disabled = true

    try {
      await submitHandler(e)
    } catch (error) {
      console.error("Form submission error:", error)
      showNotification("An error occurred. Please try again.", "error")
    } finally {
      // Reset button state
      submitButton.textContent = originalText
      submitButton.disabled = false
    }
  })
}

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener("click", function (e) {
    e.preventDefault()
    const target = document.querySelector(this.getAttribute("href"))
    if (target) {
      target.scrollIntoView({
        behavior: "smooth",
        block: "start",
      })
    }
  })
})

// Lazy loading for images
function initializeLazyLoading() {
  const images = document.querySelectorAll("img[data-src]")

  const imageObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const img = entry.target
        img.src = img.dataset.src
        img.classList.remove("lazy")
        imageObserver.unobserve(img)
      }
    })
  })

  images.forEach((img) => imageObserver.observe(img))
}

// Initialize lazy loading when DOM is ready
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initializeLazyLoading)
} else {
  initializeLazyLoading()
}

// Search functionality (if needed)
function initializeSearch() {
  const searchInput = document.querySelector(".search-input")
  if (searchInput) {
    let searchTimeout

    searchInput.addEventListener("input", (e) => {
      clearTimeout(searchTimeout)
      searchTimeout = setTimeout(() => {
        performSearch(e.target.value)
      }, 300)
    })
  }
}

function performSearch(query) {
  // Implement search functionality
  console.log("Searching for:", query)
}

// Price formatting for Indian currency
function formatIndianPrice(amount) {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(amount)
}

// Validation helpers
function validateEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return re.test(email)
}

function validatePhone(phone) {
  const re = /^[6-9]\d{9}$/
  return re.test(phone.replace(/\s+/g, ""))
}

// Local storage helpers
function setLocalStorage(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch (error) {
    console.error("Error saving to localStorage:", error)
  }
}

function getLocalStorage(key, defaultValue = null) {
  try {
    const item = localStorage.getItem(key)
    return item ? JSON.parse(item) : defaultValue
  } catch (error) {
    console.error("Error reading from localStorage:", error)
    return defaultValue
  }
}

// Export functions for use in other scripts
window.sareeStore = {
  addToCart,
  updateCartCount,
  getCart,
  saveCart,
  showNotification,
  formatPrice: formatIndianPrice,
  validateEmail,
  validatePhone,
  isLoggedIn,
  logout,
}
