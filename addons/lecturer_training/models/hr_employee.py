from odoo import _, api, fields, models
from odoo.exceptions import UserError

ROLE_GROUPS = {
    "instructor": "lecturer_training.group_instructor",
    "admin": "lecturer_training.group_training_admin",
}
# Removing a role must also remove what it implied
ALL_GROUPS = list(ROLE_GROUPS.values()) + [
    "website_slides.group_website_slides_officer",
    "website_slides.group_website_slides_manager",
]


class Employee(models.Model):
    _inherit = "hr.employee"

    # Only system administrators: choosing a role grants access rights
    training_role = fields.Selection(
        [("instructor", "Instructor"), ("admin", "Training Admin")],
        string="Training Role", groups="base.group_system",
        help="Leave empty for a learner.")

    def _training_access(self):
        """(user, role) pairs that currently grant access."""
        return [(emp.user_id, emp.training_role)
                for emp in self.sudo()
                if emp.active and emp.user_id and emp.training_role]

    def _revoke_training(self, access):
        for user, _role in access:
            user.sudo().write(
                {"groups_id": [(3, self.env.ref(xmlid).id) for xmlid in ALL_GROUPS]})

    def _grant_training(self, access):
        for user, role in access:
            if not user._is_internal():
                raise UserError(_("%s must be an internal user to be an "
                                  "instructor or training admin.", user.name))
            user.sudo().write(
                {"groups_id": [(4, self.env.ref(ROLE_GROUPS[role]).id)]})

    @api.model_create_multi
    def create(self, vals_list):
        employees = super().create(vals_list)
        employees._grant_training(employees._training_access())
        return employees

    def write(self, vals):
        if not {"training_role", "user_id", "active"} & set(vals):
            return super().write(vals)
        before = self._training_access()
        result = super().write(vals)
        after = self._training_access()
        if before != after:
            self._revoke_training(before)
            self._grant_training(after)
        return result

    def unlink(self):
        self._revoke_training(self._training_access())
        return super().unlink()
