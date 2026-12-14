(() => {
  const nav = document.getElementById('onepage-navigation');
  const track = nav.querySelector('.navigation-track');
  const tabs = Array.from(track.querySelectorAll('a'));
  const panels = tabs.map(tab => document.getElementById(tab.hash.slice(1)));
  let active = Math.max(0, tabs.findIndex(tab => tab.hash === location.hash));

  function revealTab(tab) {
    const left = track.getBoundingClientRect().left;
    const right = left + track.clientWidth;
    const bounds = tab.getBoundingClientRect();
    // Move only the horizontal track; scrollIntoView can also move the page.
    if (bounds.left < left || bounds.width > track.clientWidth) {
      track.scrollLeft += bounds.left - left;
    } else if (bounds.right > right) {
      track.scrollLeft += bounds.right - right;
    }
  }

  function setSelected(index, selected) {
    tabs[index].setAttribute('aria-selected', String(selected));
    tabs[index].tabIndex = selected ? 0 : -1;
    panels[index].hidden = !selected;
  }

  function activate(index, { updateHash = true, focus = true } = {}) {
    if (index !== active) {
      setSelected(active, false);
      setSelected(index, true);
      active = index;
    }
    if (updateHash && location.hash !== tabs[index].hash) {
      try {
        history.replaceState(null, '', tabs[index].hash);
      } catch {}
    }
    if (focus) tabs[index].focus({ preventScroll: true });
    revealTab(tabs[index]);
    const panel = panels[index];
    const heading = panel.querySelector('h2').getBoundingClientRect();
    if (heading.top < nav.getBoundingClientRect().bottom || heading.bottom > window.innerHeight) {
      panel.scrollIntoView({ block: 'start' });
    }
  }

  track.setAttribute('role', 'tablist');
  track.setAttribute('aria-label', nav.getAttribute('aria-label'));
  tabs.forEach((tab, index) => {
    const panel = panels[index];
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', panel.id);
    panel.setAttribute('role', 'tabpanel');
    panel.setAttribute('aria-labelledby', tab.id);
    panel.tabIndex = 0;
    setSelected(index, index === active);

    tab.addEventListener('click', event => {
      event.preventDefault();
      activate(index);
    });
    tab.addEventListener('keydown', event => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      let next;
      switch (event.key) {
        case 'ArrowLeft': next = (index + tabs.length - 1) % tabs.length; break;
        case 'ArrowRight': next = (index + 1) % tabs.length; break;
        case 'Home': next = 0; break;
        case 'End': next = tabs.length - 1; break;
        case ' ': next = index; break;
        // Enter uses the anchor's native click activation.
        default: return;
      }
      event.preventDefault();
      activate(next);
    });
  });
  window.addEventListener('hashchange', () => {
    const target = location.hash ? tabs.findIndex(tab => tab.hash === location.hash) : 0;
    if (target >= 0 && target !== active) activate(target, { updateHash: false, focus: false });
  });
  revealTab(tabs[active]);
  document.fonts.ready.then(() => revealTab(tabs[active]));
  window.addEventListener('resize', () => revealTab(tabs[active]));
})();
