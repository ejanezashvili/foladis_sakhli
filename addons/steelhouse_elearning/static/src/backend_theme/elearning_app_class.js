/* Courses backend look (owner's visuals, Milestone 5): the class o_sh_elearning_app is on <body> only while the app
   „კურსების მართვა“ (website_slides.website_slides_menu_root) is open, so backend_theme.scss changes nothing in the
   other apps. */
import { registry } from "@web/core/registry";

const ELEARNING_ROOT = "website_slides.website_slides_menu_root";

registry.category("services").add("sh_elearning_app_class", {
    dependencies: ["menu"],
    start(env, { menu }) {
        const update = () => {
            const app = menu.getCurrentApp();
            document.body.classList.toggle("o_sh_elearning_app", Boolean(app && app.xmlid === ELEARNING_ROOT));
        };
        env.bus.addEventListener("MENUS:APP-CHANGED", update);
        update();
    },
});
