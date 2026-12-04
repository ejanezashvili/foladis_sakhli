import {
    Many2ManyTagsAvatarUserField,
    many2ManyTagsAvatarUserField,
} from "@mail/views/web/fields/many2many_avatar_user_field/many2many_avatar_user_field";
import {
    Many2OneAvatarUserField,
    many2OneAvatarUserField,
} from "@mail/views/web/fields/many2one_avatar_user_field/many2one_avatar_user_field";
import { Component, onMounted, useRef, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { registry } from "@web/core/registry";
import { patch } from "@web/core/utils/patch";
import { FormController } from "@web/views/form/form_controller";

// Task form, field "მთავარი პასუხისმგებელი": choosing another person on a saved task asks for the
// reason first; with the reason given the task is handed over at once (saved), without it nothing
// changes. Assignees ("შემსრულებლები"): adding or removing a person on a saved task that already has
// assignees asks for the reason at once, the same way (widget "sh_assignees"); a change made some
// other way (e.g. the list) is asked for when the task is saved.
// The server refuses a change without a reason as well (models/task_handover.py).

export class ShHandoverDialog extends Component {
    static template = "steelhouse_task_flow.HandoverDialog";
    static components = { Dialog };
    static props = {
        title: String,
        from: { type: String, optional: true },
        to: { type: String, optional: true },
        note: String,
        button: String,
        confirm: Function,
        close: Function,
    };

    setup() {
        this.state = useState({ reason: "", busy: false });
        this.input = useRef("reason");
        onMounted(() => this.input.el?.focus());
    }

    get ready() {
        return this.state.reason.trim().length > 0 && !this.state.busy;
    }

    async onConfirm() {
        if (!this.ready) {
            return;
        }
        this.state.busy = true;
        try {
            await this.props.confirm(this.state.reason.trim());
        } finally {
            this.props.close();
        }
    }
}

export class ShStepWarnDialog extends Component {
    static template = "steelhouse_task_flow.StepWarnDialog";
    static components = { Dialog };
    static props = { user: String, steps: Array, close: Function };
}

export class ShResponsibleField extends Many2OneAvatarUserField {
    static template = "steelhouse_task_flow.ResponsibleField";

    setup() {
        super.setup();
        // a refused choice: the input is drawn again with the saved name
        this.redraw = useState({ key: 0 });
    }

    get m2oProps() {
        const props = super.m2oProps;
        const { record, name } = this.props;
        return {
            ...props,
            update: (value, options = {}) => {
                const old = record.data[name];
                const asks =
                    record.resId &&
                    old &&
                    !record.data.is_template &&
                    (value ? value.id : false) !== old.id;
                if (!asks) {
                    return props.update(value, options);
                }
                if (!value) {
                    // the responsible is replaced, not removed
                    this.redraw.key++;
                    return;
                }
                this.env.services.dialog.add(
                    ShHandoverDialog,
                    {
                        title: "მთავარი პასუხისმგებლის შეცვლა",
                        note: "გადაწერის შემდეგ დავალება ახალ პასუხისმგებელთან გადადის; ძველი პასუხისმგებელი მას ვეღარ ნახავს.",
                        button: "გადაწერა",
                        from: old.display_name || "",
                        to: value.display_name || "",
                        confirm: async (reason) => {
                            await record.update({ [name]: value, sh_handover_reason: reason });
                            await record.save();
                        },
                    },
                    { onClose: () => this.redraw.key++ }
                );
            },
        };
    }
}

registry.category("fields").add("sh_responsible", {
    ...many2OneAvatarUserField,
    component: ShResponsibleField,
    fieldDependencies: [
        { name: "sh_handover_reason", type: "char" },
        { name: "is_template", type: "boolean" },
    ],
    extractProps(staticInfo, dynamicInfo) {
        // no "assign to me" shortcut: it would change the field without the reason
        return { ...many2OneAvatarUserField.extractProps(staticInfo, dynamicInfo), withCommand: false };
    },
});

// Field "შემსრულებლები" on the task form: a person added or removed on a saved task that already has
// assignees - the reason is asked first; with it the change is saved at once, without it nothing changes.
// The first assignees of a task need no reason.
export class ShAssigneesField extends Many2ManyTagsAvatarUserField {
    setup() {
        super.setup();
        const update = this.update;
        this.update = (recordlist) => {
            const list = (recordlist || []).filter(
                (element) => !this.tags.some((record) => record.resId === element.id)
            );
            if (!list.length || !this.shAsks) {
                return update(recordlist);
            }
            const names = list.map((r) => r.display_name || r.name || "").join(", ");
            this.shAskReason("+ " + names, () => update(list));
        };
    }

    // D-27: a person put on from a step of the sequence is marked "⛓" (green)
    getTagProps(record) {
        const props = super.getTagProps(...arguments);
        const fromStep = this.props.record.data.sh_step_user_ids?.currentIds || [];
        if (fromStep.includes(record.resId)) {
            return { ...props, text: props.text + " ⛓", colorIndex: 10 };
        }
        return props;
    }

    get shAsks() {
        const { record, name } = this.props;
        return record.resId && !record.data.is_template && record.data[name].records.length > 0;
    }

    shAskReason(what, change) {
        const { record } = this.props;
        this.env.services.dialog.add(ShHandoverDialog, {
            title: "შემსრულებლების შეცვლა",
            note: what + ". მოხსნილი შემსრულებელი დავალებას ვეღარ ნახავს; ცვლილება და მიზეზი ინახება რეპორტში.",
            button: "შენახვა",
            confirm: async (reason) => {
                await change();
                await record.update({ sh_handover_reason: reason });
                await record.save();
            },
        });
    }

    async deleteTag(id) {
        // D-27: a person who came from a step stays while he is on an open step
        const { record, name } = this.props;
        const rec = record.data[name].records.find((r) => r.id === id);
        const fromStep = record.data.sh_step_user_ids?.currentIds || [];
        if (rec && record.resId && fromStep.includes(rec.resId)) {
            const steps = await this.env.services.orm.call("project.task", "sh_step_steps_of_user", [
                [record.resId],
                rec.resId,
            ]);
            if (steps.length) {
                this.env.services.dialog.add(ShStepWarnDialog, {
                    user: rec.data.display_name || "",
                    steps,
                });
                return;
            }
        }
        if (!this.shAsks) {
            return super.deleteTag(id);
        }
        const tag = this.props.record.data[this.props.name].records.find((r) => r.id === id);
        this.shAskReason("- " + (tag?.data.display_name || ""), () => super.deleteTag(id));
    }
}

registry.category("fields").add("sh_assignees", {
    ...many2ManyTagsAvatarUserField,
    component: ShAssigneesField,
    fieldDependencies: [
        { name: "sh_handover_reason", type: "char" },
        { name: "is_template", type: "boolean" },
        { name: "sh_step_user_ids", type: "many2many", relation: "res.users" },
    ],
    extractProps(staticInfo, dynamicInfo) {
        // no "assign to me" shortcut: it would change the field without the reason
        return { ...many2ManyTagsAvatarUserField.extractProps(staticInfo, dynamicInfo), withCommand: false };
    },
});

// Saving a task whose assignees were changed: the reason is asked first and sent with the save;
// "გაუქმება" stops the save (the form stays as edited). A task without assignees so far - no question.
patch(FormController.prototype, {
    async onWillSaveRecord(record, changes) {
        const res = await super.onWillSaveRecord(...arguments);
        if (
            res === false ||
            record.resModel !== "project.task" ||
            !record.resId ||
            !changes ||
            !("user_ids" in changes) ||
            changes.sh_handover_reason ||
            record.data.is_template
        ) {
            return res;
        }
        const commands = Array.isArray(changes.user_ids) ? changes.user_ids : [];
        const added = commands.filter((c) => c[0] === 4).length;
        const removed = commands.filter((c) => c[0] === 3).length;
        const exact = commands.length > 0 && added + removed === commands.length;
        const now = record.data.user_ids?.currentIds?.length;
        if (exact && Number.isInteger(now) && now - added + removed <= 0) {
            return res; // the first assignees of the task
        }
        const reason = await new Promise((resolve) => {
            let given = false;
            this.env.services.dialog.add(
                ShHandoverDialog,
                {
                    title: "შემსრულებლების შეცვლა",
                    note: "მოხსნილი შემსრულებელი დავალებას ვეღარ ნახავს; ცვლილება და მიზეზი ინახება რეპორტში.",
                    button: "შენახვა",
                    confirm: (text) => {
                        given = text;
                    },
                },
                { onClose: () => resolve(given) }
            );
        });
        if (!reason) {
            return false;
        }
        changes.sh_handover_reason = reason;
        return res;
    },
});
