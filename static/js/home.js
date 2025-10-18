    document.addEventListener('DOMContentLoaded', function() {
      // Custom cursor
      const cursor = document.querySelector('.cursor');
      const cursorFollower = document.querySelector('.cursor-follower');
      
      document.addEventListener('mousemove', function(e) {
        cursor.style.left = e.clientX + 'px';
        cursor.style.top = e.clientY + 'px';
        
        setTimeout(function() {
          cursorFollower.style.left = e.clientX + 'px';
          cursorFollower.style.top = e.clientY + 'px';
        }, 100);
      });
      
      // Hover effect for cursor
      const hoverElements = document.querySelectorAll('a, button, .filter-chip, .service-card, .blog-card, .portfolio-item');
      
      hoverElements.forEach(el => {
        el.addEventListener('mouseenter', () => {
          cursor.classList.add('hover');
          cursorFollower.classList.add('hover');
        });
        
        el.addEventListener('mouseleave', () => {
          cursor.classList.remove('hover');
          cursorFollower.classList.remove('hover');
        });
        
        el.addEventListener('click', () => {
          cursor.classList.add('click');
          setTimeout(() => {
            cursor.classList.remove('click');
          }, 500);
        });
      });
      
      // Mobile menu toggle
      const mobileToggle = document.querySelector('.mobile-toggle');
      const navMenu = document.querySelector('.nav-menu');
      
      mobileToggle.addEventListener('click', function() {
        this.classList.toggle('active');
        navMenu.classList.toggle('active');
        document.body.style.overflow = navMenu.classList.contains('active') ? 'hidden' : '';
      });
      
      // Search toggle
      const searchToggle = document.querySelector('.search-toggle');
      const searchContainer = document.querySelector('.search-container');
      
      searchToggle.addEventListener('click', function() {
        searchContainer.classList.toggle('active');
        if (searchContainer.classList.contains('active')) {
          searchContainer.querySelector('.search-input').focus();
        }
      });
      
      // Close search when clicking outside
      document.addEventListener('click', function(e) {
        if (!searchToggle.contains(e.target) && !searchContainer.contains(e.target)) {
          searchContainer.classList.remove('active');
        }
      });
      
      // Close search with ESC key
      document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
          searchContainer.classList.remove('active');
        }
      });
      
      // Navbar scroll effect
      const navbar = document.getElementById('navbar');
      
      window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
          navbar.classList.add('scrolled');
        } else {
          navbar.classList.remove('scrolled');
        }
      });
      
      // Scroll spy for navigation
      const sections = document.querySelectorAll('section');
      const navLinks = document.querySelectorAll('.nav-link');
      
      function updateActiveNavLink() {
        let scrollPosition = window.scrollY + 100;
        
        sections.forEach(section => {
          const sectionTop = section.offsetTop;
          const sectionHeight = section.offsetHeight;
          const sectionId = section.getAttribute('id');
          
          if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
            navLinks.forEach(link => {
              link.classList.remove('active');
              if (link.getAttribute('href') === `#${sectionId}`) {
                link.classList.add('active');
              }
            });
          }
        });
      }
      
      window.addEventListener('scroll', updateActiveNavLink);
      
      // Back to top button
      const backToTopButton = document.querySelector('.back-to-top');
      
      window.addEventListener('scroll', function() {
        if (window.scrollY > 500) {
          backToTopButton.classList.add('visible');
        } else {
          backToTopButton.classList.remove('visible');
        }
      });
      
      backToTopButton.addEventListener('click', function(e) {
        e.preventDefault();
        window.scrollTo({
          top: 0,
          behavior: 'smooth'
        });
      });
      
      // Services filtering
      const serviceFilters = document.querySelectorAll('.services-filters .filter-chip');
      const serviceCards = document.querySelectorAll('.service-card');
      
      serviceFilters.forEach(filter => {
        filter.addEventListener('click', function() {
          // Remove active class from all filters
          serviceFilters.forEach(f => f.classList.remove('active'));
          
          // Add active class to clicked filter
          this.classList.add('active');
          
          const filterValue = this.getAttribute('data-filter');
          
          // Show/hide service cards based on filter
          serviceCards.forEach(card => {
            if (filterValue === 'all') {
              card.style.display = 'block';
            } else {
              const cardCategories = card.getAttribute('data-category').split(' ');
              if (cardCategories.includes(filterValue)) {
                card.style.display = 'block';
              } else {
                card.style.display = 'none';
              }
            }
          });
        });
      });
      
      // Portfolio filtering
      const portfolioFilters = document.querySelectorAll('.portfolio-filters .filter-chip');
      const portfolioItems = document.querySelectorAll('.portfolio-item');
      
      portfolioFilters.forEach(filter => {
        filter.addEventListener('click', function() {
          // Remove active class from all filters
          portfolioFilters.forEach(f => f.classList.remove('active'));
          
          // Add active class to clicked filter
          this.classList.add('active');
          
          const filterValue = this.getAttribute('data-filter');
          
          // Show/hide portfolio items based on filter
          portfolioItems.forEach(item => {
            if (filterValue === 'all') {
              item.style.display = 'block';
            } else {
              const itemCategories = item.getAttribute('data-category').split(' ');
              if (itemCategories.includes(filterValue)) {
                item.style.display = 'block';
              } else {
                item.style.display = 'none';
              }
            }
          });
        });
      });
      
      // Form validation
      const contactForm = document.getElementById('contactForm');
      
      if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
          e.preventDefault();
          
          // Simple validation
          const nameInput = document.getElementById('name');
          const emailInput = document.getElementById('email');
          const messageInput = document.getElementById('message');
          
          let isValid = true;
          
          if (!nameInput.value.trim()) {
            isValid = false;
            highlightError(nameInput);
          } else {
            removeError(nameInput);
          }
          
          if (!emailInput.value.trim() || !isValidEmail(emailInput.value)) {
            isValid = false;
            highlightError(emailInput);
          } else {
            removeError(emailInput);
          }
          
          if (!messageInput.value.trim()) {
            isValid = false;
            highlightError(messageInput);
          } else {
            removeError(messageInput);
          }
          
          if (isValid) {
            // Form is valid - in a real application, you would submit the form here
            alert('Thank you for your message! We will get back to you soon.');
            contactForm.reset();
          }
        });
      }
      
      function highlightError(input) {
        input.style.borderColor = '#EF4444';
      }
      
      function removeError(input) {
        input.style.borderColor = '#1E293B';
      }
      
      function isValidEmail(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
      }
      
      // Animation on scroll
      const animatedElements = document.querySelectorAll('.service-card, .portfolio-item, .blog-card');
      
      function checkIfInView() {
        animatedElements.forEach(element => {
          const elementTop = element.getBoundingClientRect().top;
          const elementVisible = 150;
          
          if (elementTop < window.innerHeight - elementVisible) {
            element.classList.add('fade-in');
          }
        });
      }
      
      // Initial check
      checkIfInView();
      
      // Check on scroll
      window.addEventListener('scroll', checkIfInView);
    });


    document.addEventListener('DOMContentLoaded', function() {
      // Replace with your location coordinates
      const latitude = 31.582045;   // Example: Lahore
      const longitude = 74.329376;

      const map = L.map('map').setView([latitude, longitude], 13);

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/">OpenStreetMap</a> contributors'
      }).addTo(map);

      L.marker([latitude, longitude])
        .addTo(map)
        .bindPopup('NexPlumb Headquarters')
        .openPopup();
    });