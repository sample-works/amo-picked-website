/**
 * AMO PICKED PHOTOGRAPHY — Modern Interactive UI & Session Configurator
 */
function initAmoSite() {
  const navbar = document.getElementById('navbar');
  const scrollProgress = document.getElementById('scrollProgress');
  const mobileToggle = document.getElementById('mobileToggle');
  const navLinks = document.getElementById('navLinks');
  const themeToggle = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');

  // Ensure Blogs nav link exists even on cached/static Blogger templates
  if (navLinks && !navLinks.querySelector('a[href$="#blogger-journal-slot"]')) {
    const blogLi = document.createElement('li');
    const blogLink = document.createElement('a');
    blogLink.href = '#blogger-journal-slot';
    blogLink.textContent = 'Blogs';
    blogLi.appendChild(blogLink);
    const bookLi = navLinks.querySelector('a[href$="#book"]')?.closest('li');
    if (bookLi) navLinks.insertBefore(blogLi, bookLi);
    else navLinks.appendChild(blogLi);
  }

  if (document.title.includes('<data:blog.pageName/>')) {
    document.title = 'Amo Picked Photography — Arugam Bay & Weligama Photo, Video & Drone';
  }

  // Light / Dark theme toggle
  const applyTheme = (theme) => {
    if (theme === 'dark') {
      document.documentElement.setAttribute('data-theme', 'dark');
      if (themeIcon) themeIcon.textContent = '☀';
    } else {
      document.documentElement.removeAttribute('data-theme');
      if (themeIcon) themeIcon.textContent = '☾';
    }
  };

  try {
    const saved = localStorage.getItem('amo-theme');
    if (saved) applyTheme(saved);
  } catch {
    // ignore storage errors
  }

  themeToggle?.addEventListener('click', () => {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const next = isDark ? 'light' : 'dark';
    applyTheme(next);
    try {
      localStorage.setItem('amo-theme', next);
    } catch {
      // ignore storage errors
    }
  });

  // Scroll progress & floating navbar shadow
  const onScroll = () => {
    const y = window.scrollY;
    navbar?.classList.toggle('scrolled', y > 24);
    if (scrollProgress) {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const pct = max > 0 ? Math.min(100, (y / max) * 100) : 0;
      scrollProgress.style.width = `${pct}%`;
    }
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile menu
  if (mobileToggle && navLinks) {
    const toggleLabel = mobileToggle.querySelector('span');
    const closeMenu = () => {
      navLinks.classList.remove('mobile-open');
      mobileToggle.setAttribute('aria-expanded', 'false');
      if (toggleLabel) toggleLabel.textContent = 'Menu';
    };

    mobileToggle.addEventListener('click', (e) => {
      e.stopPropagation();
      const open = navLinks.classList.toggle('mobile-open');
      mobileToggle.setAttribute('aria-expanded', String(open));
      if (toggleLabel) toggleLabel.textContent = open ? 'Close' : 'Menu';
    });

    navLinks.querySelectorAll('a').forEach((a) => {
      a.addEventListener('click', closeMenu);
    });

    document.addEventListener('click', (e) => {
      if (navLinks.classList.contains('mobile-open') && !navbar?.contains(e.target)) {
        closeMenu();
      }
    });
  }

  // Smooth reveal animations (also reveal elements already scrolled past)
  const reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting || e.boundingClientRect.top < window.innerHeight) {
            e.target.classList.add('visible');
            io.unobserve(e.target);
          }
        });
      },
      { threshold: 0.05 }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add('visible'));
  }

  // Portfolio filtering
  const filterBtns = document.querySelectorAll('.filter-btn');
  const galleryItems = Array.from(document.querySelectorAll('.gallery-item'));

  filterBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      filterBtns.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      const f = btn.dataset.filter;
      galleryItems.forEach((item) => {
        const cats = (item.dataset.category || '').split(' ');
        item.classList.toggle('hidden', f !== 'all' && !cats.includes(f));
      });
    });
  });

  // Smooth Lightbox with counter
  const lightbox = document.getElementById('lightbox');
  const lightboxImg = document.getElementById('lightboxImg');
  const lightboxTitle = document.getElementById('lightboxTitle');
  const lightboxMeta = document.getElementById('lightboxMeta');
  const lightboxClose = document.getElementById('lightboxClose');
  const lightboxPrev = document.getElementById('lightboxPrev');
  const lightboxNext = document.getElementById('lightboxNext');
  let currentIndex = 0;

  const visibleItems = () => galleryItems.filter((i) => !i.classList.contains('hidden'));

  const openLightbox = (idx) => {
    const items = visibleItems();
    if (!items.length) return;
    currentIndex = (idx + items.length) % items.length;
    const item = items[currentIndex];
    const img = item.querySelector('img');
    const title = item.querySelector('h4')?.textContent || '';
    const cat = item.querySelector('.gallery-overlay span')?.textContent || '';

    lightboxImg.src = img.src;
    lightboxImg.alt = img.alt;
    lightboxTitle.textContent = title;
    lightboxMeta.textContent = `${cat} · ${currentIndex + 1} / ${items.length}`;
    lightbox.classList.add('open');
    document.body.style.overflow = 'hidden';
  };

  const closeLightbox = () => {
    lightbox.classList.remove('open');
    document.body.style.overflow = '';
  };

  galleryItems.forEach((item) => {
    item.addEventListener('click', () => {
      openLightbox(visibleItems().indexOf(item));
    });
  });

  lightboxClose?.addEventListener('click', closeLightbox);
  lightboxPrev?.addEventListener('click', () => openLightbox(currentIndex - 1));
  lightboxNext?.addEventListener('click', () => openLightbox(currentIndex + 1));
  lightbox?.addEventListener('click', (e) => {
    if (e.target === lightbox) closeLightbox();
  });
  document.addEventListener('keydown', (e) => {
    if (!lightbox?.classList.contains('open')) return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') openLightbox(currentIndex - 1);
    if (e.key === 'ArrowRight') openLightbox(currentIndex + 1);
  });

  // Coast switcher tabs
  const coastTabs = document.querySelectorAll('.coast-tab');
  const coastPanes = document.querySelectorAll('.coast-pane');
  coastTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      coastTabs.forEach((t) => t.classList.remove('active'));
      coastPanes.forEach((p) => p.classList.remove('active'));
      tab.classList.add('active');
      document.getElementById(`coast-${tab.dataset.coast}`)?.classList.add('active');
    });
  });

  // Interactive Session Configurator
  const coastChips = document.querySelectorAll('#coastChips .chip-btn');
  const coverageChips = document.querySelectorAll('#coverageChips .chip-btn');
  const shootChips = document.querySelectorAll('#shootChips .chip-btn');
  const groupSelect = document.getElementById('sessionGroup');
  const summaryText = document.getElementById('summaryText');

  const getActiveSingle = (nodes, fallback) => {
    const found = Array.from(nodes).find((n) => n.classList.contains('active'));
    return found ? found.dataset.val : fallback;
  };

  const getActiveMulti = (nodes) => {
    const vals = Array.from(nodes)
      .filter((n) => n.classList.contains('active'))
      .map((n) => n.dataset.val);
    return vals.length ? vals.join(' + ') : 'Photography';
  };

  const updateSummary = () => {
    if (!summaryText) return;
    const coast = getActiveSingle(coastChips, 'Arugam Bay');
    const shoot = getActiveSingle(shootChips, 'Surf');
    const cov = getActiveMulti(coverageChips);
    const group = groupSelect?.value || 'Individual (1 person)';
    summaryText.textContent = `${coast} · ${shoot} · ${cov} · ${group}`;
  };

  coastChips.forEach((btn) => {
    btn.addEventListener('click', () => {
      coastChips.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      updateSummary();
    });
  });

  shootChips.forEach((btn) => {
    btn.addEventListener('click', () => {
      shootChips.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      updateSummary();
    });
  });

  coverageChips.forEach((btn) => {
    btn.addEventListener('click', () => {
      const activeCount = Array.from(coverageChips).filter((b) => b.classList.contains('active')).length;
      if (btn.classList.contains('active') && activeCount === 1) return;
      btn.classList.toggle('active');
      updateSummary();
    });
  });

  groupSelect?.addEventListener('change', updateSummary);

  // Quick-select from service cards
  document.querySelectorAll('[data-select-shoot]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const targetShoot = btn.dataset.selectShoot;
      shootChips.forEach((c) => {
        c.classList.toggle('active', c.dataset.val === targetShoot);
      });
      if (btn.dataset.addDrone === 'true') {
        coverageChips.forEach((c) => {
          if (c.dataset.val === '4K Drone') c.classList.add('active');
        });
      }
      updateSummary();
      document.getElementById('book')?.scrollIntoView({ behavior: 'smooth' });
    });
  });

  // Seamless right-to-left infinite duplication for Google reviews marquee
  const reviewsTrack = document.getElementById('reviewsTrack');
  if (reviewsTrack && !reviewsTrack.dataset.cloned) {
    reviewsTrack.dataset.cloned = 'true';
    reviewsTrack.innerHTML += reviewsTrack.innerHTML;
  }

  // Blogger live JSON feed & article renderer (works in BOTH Classic & Layouts themes)
  (function initBloggerFeed() {
    const isBloggerHost = /\.blogspot\.|\.blogger\./i.test(window.location.hostname) || !!document.getElementById('blogger-journal-slot');
    if (!isBloggerHost) return;

    const path = window.location.pathname;
    const isArticle = /^\/\d{4}\/\d{2}\/|^\/p\//.test(path);
    const topMain = document.getElementById('top');
    let slot = document.getElementById('blogger-journal-slot');

    if (!slot) {
      slot = document.createElement('section');
      slot.id = 'blogger-journal-slot';
      slot.className = 'section';
      const footer = document.querySelector('footer.footer');
      if (footer && footer.parentNode) {
        footer.parentNode.insertBefore(slot, footer);
      }
    }

    if (isArticle && topMain) {
      topMain.style.display = 'none';
      document.querySelectorAll('.navbar a[href^="#"]').forEach((a) => {
        const href = a.getAttribute('href');
        if (href && href !== '#top') a.setAttribute('href', `/${href}`);
        else if (href === '#top') a.setAttribute('href', '/');
      });
    }

    const escapeHtml = (str) =>
      String(str || '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

    const formatDate = (iso) => {
      try {
        return new Date(iso).toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
      } catch {
        return '';
      }
    };

    const getEntryUrl = (entry) => {
      const alt = (entry.link || []).find((l) => l.rel === 'alternate');
      return alt ? alt.href : '#';
    };

    const extractThumbAndExcerpt = (htmlStr) => {
      const tmp = document.createElement('div');
      tmp.innerHTML = htmlStr || '';
      const img = tmp.querySelector('img');
      const thumb = img ? img.getAttribute('src') : '';
      const text = (tmp.textContent || '').replace(/\s+/g, ' ').trim();
      const excerpt = text.length > 135 ? `${text.slice(0, 135).trim()}…` : text;
      return { thumb, excerpt };
    };

    const fetchAllPosts = async () => {
      const allEntries = [];
      const pageSize = 150;
      let startIndex = 1;

      while (startIndex <= 600) {
        const res = await fetch(`/feeds/posts/default?alt=json&max-results=${pageSize}&start-index=${startIndex}`);
        if (!res.ok) throw new Error('Feed fetch failed');
        const data = await res.json();
        const batch = data?.feed?.entry || [];
        allEntries.push(...batch);
        if (batch.length < pageSize) break;
        startIndex += pageSize;
      }

      return allEntries;
    };

    fetchAllPosts()
      .then((entries) => {
        if (!entries.length) return;

        if (isArticle) {
          const match =
            entries.find((e) => {
              try {
                return new URL(getEntryUrl(e)).pathname === path;
              } catch {
                return false;
              }
            }) || entries[0];

          const title = match.title?.$t || '';
          const bodyHtml = match.content?.$t || match.summary?.$t || '';
          const dateStr = formatDate(match.published?.$t);
          const labels = (match.category || []).map((c) => c.term).filter(Boolean);

          document.title = `${title} — Amo Picked Photography`;
          slot.style.display = 'block';
          slot.innerHTML = `
            <div class="container">
              <div style="max-width:860px;margin:0 auto 1.25rem;">
                <a class="btn btn-soft btn-sm" href="/">← All Services &amp; Portfolio</a>
              </div>
              <article class="article-card">
                <div class="journal-tags">
                  ${dateStr ? `<span>${escapeHtml(dateStr)}</span>` : ''}
                  ${labels.map((l) => `<span>${escapeHtml(l)}</span>`).join('')}
                </div>
                <h1>${escapeHtml(title)}</h1>
                <div class="article-body">${bodyHtml}</div>
              </article>
              <div class="reviews-strip" style="max-width:860px;margin:2rem auto 0;">
                <div>
                  <h3>Ready to Book a Shoot in Arugam Bay or Weligama?</h3>
                  <p class="section-sub">Open 24 hours · Photo, Video &amp; 4K Drone · 4.9★ (58 Google Reviews)</p>
                </div>
                <div class="reviews-actions">
                  <a class="btn btn-primary btn-sm" href="https://wa.me/94771437301" target="_blank" rel="noopener">WhatsApp +94 77 143 7301</a>
                  <a class="btn btn-soft btn-sm" href="/#book">Book Session</a>
                </div>
              </div>
            </div>`;
        } else {
          const cardsHtml = entries
            .map((e) => {
              const title = e.title?.$t || 'Photography Story';
              const url = getEntryUrl(e);
              const dateStr = formatDate(e.published?.$t);
              const labels = (e.category || []).map((c) => c.term).filter(Boolean).slice(0, 2);
              const { thumb, excerpt } = extractThumbAndExcerpt(e.content?.$t || e.summary?.$t || '');
              return `
                <article class="journal-card">
                  ${thumb ? `<a href="${escapeHtml(url)}" class="journal-thumb"><img src="${escapeHtml(thumb)}" alt="${escapeHtml(title)}" loading="lazy" /></a>` : ''}
                  <div class="journal-body">
                    <div>
                      ${dateStr ? `<span class="journal-date">${escapeHtml(dateStr)}</span>` : ''}
                      <h3><a href="${escapeHtml(url)}">${escapeHtml(title)}</a></h3>
                      <p>${escapeHtml(excerpt)}</p>
                    </div>
                    <div>
                      ${labels.length ? `<div class="journal-tags" style="margin-bottom:0.75rem;">${labels.map((l) => `<span>${escapeHtml(l)}</span>`).join('')}</div>` : ''}
                      <a href="${escapeHtml(url)}" class="text-action">Read Guide →</a>
                    </div>
                  </div>
                </article>`;
            })
            .join('');

          slot.style.display = 'block';
          slot.innerHTML = `
            <div class="container">
              <div class="section-top">
                <div>
                  <span class="pill-tag">Photo Journal</span>
                  <h2 class="section-title">Stories &amp; Location Guides</h2>
                </div>
                <p class="section-sub">Surf spots, travel tips, and recent shoots in Arugam Bay &amp; Weligama.</p>
              </div>
              <div class="journal-grid">${cardsHtml}</div>
            </div>`;
          if (window.location.hash === '#blogger-journal-slot') {
            slot.scrollIntoView({ behavior: 'smooth' });
          }
        }
      })
      .catch(() => {
        // Keep existing layout if feed unavailable
      });
  })();

  // 1) Optional automatic live Instagram feed via Behold.so (free Meta API bridge)
  // Connect @amo_picked at https://behold.so and paste your JSON feed URL below:
  const AMO_BEHOLD_FEED_URL = '';

  // 2) Or paste specific @amo_picked Instagram post/reel URLs here:
  const AMO_IG_POSTS = [
    'https://www.instagram.com/amo_picked/reel/DedshKKOaak/',
    'https://www.instagram.com/amo_picked/p/DcXp4PHM4km/',
    'https://www.instagram.com/elrusina/p/DbAvE1jjZWM/',
    'https://www.instagram.com/amo_picked/p/DaoogthylyI/',
    'https://www.instagram.com/amo_picked/reel/DZomb1SSeS7/',
    'https://www.instagram.com/amo_picked/p/C8f72WnS509/',
  ];

  const igFeedGrid = document.getElementById('igFeedGrid');
  const igEmbedMount = document.getElementById('igEmbedMount');
  const igFallback = document.getElementById('igFallback');

  if (AMO_BEHOLD_FEED_URL && igFeedGrid) {
    fetch(AMO_BEHOLD_FEED_URL)
      .then((res) => res.json())
      .then((data) => {
        const posts = (data.posts || data || []).slice(0, 5);
        if (!posts.length) return;
        igFeedGrid.innerHTML = posts
          .map((p) => {
            const img = p.sizes?.medium?.mediaUrl || p.thumbnailUrl || p.mediaUrl || '';
            const caption = (p.prunedCaption || p.caption || 'View post on @amo_picked').slice(0, 72);
            const badge = p.mediaType === 'VIDEO' ? 'Reel' : p.mediaType === 'CAROUSEL_ALBUM' ? 'Album' : 'Photo';
            return `<a href="${p.permalink}" target="_blank" rel="noopener" class="ig-tile">
              <span class="ig-badge">${badge}</span>
              <img src="${img}" alt="Amo Picked Instagram post" loading="lazy" />
              <div class="ig-tile-overlay">
                <strong>${caption}</strong>
                <span>View on @amo_picked →</span>
              </div>
            </a>`;
          })
          .join('');
        igFeedGrid.style.display = 'grid';
        if (igFallback) igFallback.style.display = 'none';
      })
      .catch(() => {
        // Keep clean fallback card if feed fetch fails
      });
  } else if (igEmbedMount && AMO_IG_POSTS.length) {
    igEmbedMount.innerHTML = AMO_IG_POSTS.map((url) => {
      const m = url.match(/instagram\.com\/(?:[^/]+\/)?(p|reel)\/([^/?#]+)/i);
      const embedSrc = m
        ? `https://www.instagram.com/${m[1].toLowerCase()}/${m[2]}/embed/`
        : `${url.replace(/\/+$/, '')}/embed/`;
      return `<iframe class="ig-embed-frame" src="${embedSrc}" loading="lazy" allowtransparency="true" allow="autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share" title="Instagram post from @amo_picked"></iframe>`;
    }).join('');
    igEmbedMount.style.display = 'grid';
    if (igFallback) igFallback.style.display = 'none';
  }

  // Booking form -> WhatsApp & Copy
  const bookingForm = document.getElementById('bookingForm');
  const formFeedback = document.getElementById('formFeedback');
  const copyBriefBtn = document.getElementById('copyBriefBtn');

  const buildMessage = () => {
    const name = document.getElementById('clientName')?.value.trim() || 'Guest';
    const coast = getActiveSingle(coastChips, 'Arugam Bay');
    const cov = getActiveMulti(coverageChips);
    const shoot = getActiveSingle(shootChips, 'Surf');
    const group = groupSelect?.value || 'Individual (1 person)';
    const date = document.getElementById('sessionDate')?.value.trim() || 'Flexible dates';
    const notes = document.getElementById('sessionNotes')?.value.trim();

    return [
      'Hello Amo Picked Photography!',
      'Session Inquiry:',
      `• Name: ${name}`,
      `• Coast: ${coast}`,
      `• Shoot Type: ${shoot}`,
      `• Coverage: ${cov}`,
      `• Group: ${group}`,
      `• Preferred Date: ${date}`,
      notes ? `• Notes: ${notes}` : null,
    ]
      .filter(Boolean)
      .join('\n');
  };

  bookingForm?.addEventListener('submit', (e) => {
    e.preventDefault();
    const url = `https://wa.me/94771437301?text=${encodeURIComponent(buildMessage())}`;
    if (formFeedback) formFeedback.textContent = 'Opening WhatsApp with your session brief...';
    window.open(url, '_blank', 'noopener');
  });

  copyBriefBtn?.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(buildMessage());
      if (formFeedback) formFeedback.textContent = 'Copied! Paste into WhatsApp or Instagram DM (@amo_picked).';
    } catch {
      if (formFeedback) formFeedback.textContent = 'Ready to message on WhatsApp (+94 77 143 7301) or @amo_picked.';
    }
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initAmoSite);
} else {
  initAmoSite();
}
