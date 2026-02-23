document.addEventListener("DOMContentLoaded", function () {
  // ============================================
  // Scroll Animations - Intersection Observer
  // ============================================
  const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
  };

  const animateOnScroll = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        // Stagger children animations
        const children = entry.target.querySelectorAll('.animate-child');
        children.forEach((child, index) => {
          child.style.transitionDelay = `${index * 0.1}s`;
          child.classList.add('visible');
        });
      }
    });
  }, observerOptions);

  // Observe all sections and cards
  document.querySelectorAll('.section, .section-header, .package-card, .destination-card, .testimonial-card, .why-card, .stat-item').forEach(el => {
    el.classList.add('animate-on-scroll');
    animateOnScroll.observe(el);
  });

  // ============================================
  // Navbar Scroll Effect
  // ============================================
  const navbar = document.querySelector('.navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
      } else {
        navbar.classList.remove('scrolled');
      }
    });
  }

  // ============================================
  // Ripple Effect for Hero Buttons
  // ============================================
  document.querySelectorAll('.hero-btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
      const rect = this.getBoundingClientRect();
      const ripple = document.createElement('span');
      ripple.className = 'ripple';
      ripple.style.left = (e.clientX - rect.left) + 'px';
      ripple.style.top = (e.clientY - rect.top) + 'px';
      this.appendChild(ripple);
      
      setTimeout(() => ripple.remove(), 600);
    });
  });

  // ============================================
  // Counter Animation for Stats
  // ============================================
  const animateCounter = (el) => {
    const target = el.innerText;
    const isNumber = /^\d+/.test(target);
    
    if (isNumber) {
      const num = parseInt(target);
      const suffix = target.replace(/[\d,]/g, '');
      let current = 0;
      const increment = num / 50;
      const timer = setInterval(() => {
        current += increment;
        if (current >= num) {
          el.innerText = target;
          clearInterval(timer);
        } else {
          el.innerText = Math.floor(current) + suffix;
        }
      }, 30);
    }
  };

  const statsObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const statNumbers = entry.target.querySelectorAll('.stat-number');
        statNumbers.forEach(animateCounter);
        statsObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.5 });

  const statsSection = document.querySelector('.stats-section');
  if (statsSection) {
    statsObserver.observe(statsSection);
  }

  // ============================================
  // Parallax Effect for Hero
  // ============================================
  const heroSection = document.querySelector('.hero-section');
  if (heroSection) {
    window.addEventListener('scroll', () => {
      const scrolled = window.pageYOffset;
      const rate = scrolled * 0.3;
      heroSection.style.backgroundPositionY = `calc(50% + ${rate}px)`;
    });
  }

  // ============================================
  // Availability Calendar
  // ============================================
  const calendarEl = document.getElementById("availabilityCalendar");
  if (calendarEl) {
    const pkgId = calendarEl.dataset.packageId;
    if (pkgId) {
      fetch(`/api/packages/${pkgId}/dates/`)
        .then((res) => res.json())
        .then((data) => {
          renderAvailabilityCalendar(calendarEl, data.dates);
        })
        .catch(() => {
          calendarEl.innerHTML = "<div class='text-danger small'>Could not load dates.</div>";
        });
    }
  }

  function renderAvailabilityCalendar(container, dates) {
    if (!dates || !dates.length) {
      container.innerHTML = "<div class='small text-muted'>No scheduled group departures yet. Choose any date in the booking form and we'll suggest options.</div>";
      return;
    }

    const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

    const byMonth = {};
    dates.forEach(d => {
      const start = new Date(d.start);
      const key = `${start.getFullYear()}-${String(start.getMonth()).padStart(2, '0')}`;
      if (!byMonth[key]) byMonth[key] = [];
      byMonth[key].push({ start, meta: d });
    });

    let html = "";
    Object.keys(byMonth).sort().forEach(key => {
      const sample = byMonth[key][0].start;
      html += `<div class="mb-3">
        <div class="fw-semibold small mb-2">${monthNames[sample.getMonth()]} ${sample.getFullYear()}</div>
        <div class="d-flex flex-wrap gap-2">`;
      
      byMonth[key].forEach(obj => {
        const st = obj.start;
        const dateStr = `${st.getDate()} ${monthNames[st.getMonth()]}`;
        let badgeClass = "bg-success";
        let statusText = "Open";
        
        if (obj.meta.status === "filling_fast") {
          badgeClass = "bg-warning text-dark";
          statusText = "Filling Fast";
        } else if (obj.meta.status === "closed") {
          badgeClass = "bg-secondary";
          statusText = "Closed";
        }
        
        html += `<span class="badge ${badgeClass} rounded-pill" title="${statusText} - ${obj.meta.available_seats} seats">${dateStr}</span>`;
      });
      
      html += `</div></div>`;
    });
    
    html += `<div class="small text-muted mt-2 pt-2 border-top">
      <span class="badge bg-success me-1">●</span> Open
      <span class="badge bg-warning text-dark mx-1">●</span> Filling Fast
      <span class="badge bg-secondary ms-1">●</span> Closed
    </div>`;
    
    container.innerHTML = html;
  }

  // ============================================
  // Smooth scroll for anchor links
  // ============================================
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      const href = this.getAttribute('href');
      if (href !== '#') {
        e.preventDefault();
        const target = document.querySelector(href);
        if (target) {
          target.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
          });
        }
      }
    });
  });

  // ============================================
  // Initialize Bootstrap tooltips
  // ============================================
  const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
  tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl);
  });

  // ============================================
  // Page Load Animations
  // ============================================
  const pageHeader = document.querySelector('.page-header');
  if (pageHeader) {
    pageHeader.classList.add('fade-in');
  }

  // Animate content cards with stagger
  const contentCards = document.querySelectorAll('.content-card');
  contentCards.forEach((card, index) => {
    card.style.animationDelay = `${0.1 + (index * 0.15)}s`;
  });

  // Animate booking card
  const bookingCard = document.querySelector('.booking-card');
  if (bookingCard) {
    bookingCard.style.opacity = '0';
    bookingCard.style.transform = 'translateX(30px)';
    setTimeout(() => {
      bookingCard.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
      bookingCard.style.opacity = '1';
      bookingCard.style.transform = 'translateX(0)';
    }, 300);
  }

  // ============================================
  // Form Input Animations
  // ============================================
  const formControls = document.querySelectorAll('.form-control, .form-select');
  formControls.forEach(input => {
    input.addEventListener('focus', function() {
      this.parentElement.classList.add('input-focused');
    });
    input.addEventListener('blur', function() {
      this.parentElement.classList.remove('input-focused');
    });
  });

  // ============================================
  // Button Hover Effects
  // ============================================
  const buttons = document.querySelectorAll('.btn');
  buttons.forEach(btn => {
    btn.addEventListener('mouseenter', function(e) {
      const rect = this.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      
      this.style.setProperty('--mouse-x', `${x}px`);
      this.style.setProperty('--mouse-y', `${y}px`);
    });
  });

  // ============================================
  // Card Hover Tilt Effect (subtle)
  // ============================================
  const cards = document.querySelectorAll('.package-card, .testimonial-card, .why-card');
  cards.forEach(card => {
    card.addEventListener('mousemove', function(e) {
      const rect = this.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      
      const centerX = rect.width / 2;
      const centerY = rect.height / 2;
      
      const rotateX = (y - centerY) / 20;
      const rotateY = (centerX - x) / 20;
      
      this.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-10px)`;
    });
    
    card.addEventListener('mouseleave', function() {
      this.style.transform = 'perspective(1000px) rotateX(0) rotateY(0) translateY(0)';
    });
  });

  // ============================================
  // Lazy Load Images
  // ============================================
  const lazyImages = document.querySelectorAll('img[data-src]');
  const imageObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const img = entry.target;
        img.src = img.dataset.src;
        img.classList.add('loaded');
        observer.unobserve(img);
      }
    });
  });
  
  lazyImages.forEach(img => imageObserver.observe(img));

  // ============================================
  // Scroll Progress Indicator
  // ============================================
  const progressBar = document.createElement('div');
  progressBar.className = 'scroll-progress';
  progressBar.style.cssText = `
    position: fixed;
    top: 0;
    left: 0;
    height: 3px;
    background: linear-gradient(90deg, #c9a227, #d4af37);
    z-index: 9999;
    transition: width 0.1s ease;
    width: 0%;
  `;
  document.body.appendChild(progressBar);

  window.addEventListener('scroll', () => {
    const scrollTop = window.scrollY;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    const progress = (scrollTop / docHeight) * 100;
    progressBar.style.width = `${progress}%`;
  });
});
