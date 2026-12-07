/** @odoo-module ignore **/
/* A course material PDF opens fitted to the width (an A4 page is readable at once, scrolled down) instead of the
   whole page squeezed into the height (owner 2026-12-07). Patches the standard viewer of website_slides. */
(function () {
    const Viewer = globalThis.PDFSlidesViewer;
    if (!Viewer) {
        return;
    }
    Viewer.prototype.getScaleToFit = function (page) {
        return this.canvas.parentNode.clientWidth / page.view[2];
    };
})();
