/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class FarmerDashboard extends Component {
    static template = "farmer_management.Dashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        this.state = useState({
            totalFarmers: 0,
            activeOrders: 0,
            draftOrders: 0,
            confirmedOrders: 0,
            deliveredOrders: 0,
            paidOrders: 0,
            loading: true,
        });

        onWillStart(async () => {
            await this._loadData();
        });
    }

    async _loadData() {
        const [
            totalFarmers,
            draftOrders,
            confirmedOrders,
            deliveredOrders,
            paidOrders,
        ] = await Promise.all([
            this.orm.searchCount("farmer.farmer", []),
            this.orm.searchCount("farmer.order", [["state", "=", "draft"]]),
            this.orm.searchCount("farmer.order", [["state", "=", "confirmed"]]),
            this.orm.searchCount("farmer.order", [["state", "=", "delivered"]]),
            this.orm.searchCount("farmer.order", [["state", "=", "paid"]]),
        ]);

        Object.assign(this.state, {
            totalFarmers,
            draftOrders,
            confirmedOrders,
            deliveredOrders,
            paidOrders,
            activeOrders: confirmedOrders + deliveredOrders,
            loading: false,
        });
    }

    openFarmers() {
        this.action.doAction("farmer_management.action_farmer_farmer");
    }

    openOrdersByStatus(status) {
        this.action.doAction({
            name: "Orders",
            type: "ir.actions.act_window",
            res_model: "farmer.order",
            view_mode: "list,kanban,form",
            views: [[false, "list"], [false, "kanban"], [false, "form"]],
            domain: status ? [["state", "=", status]] : [],
        });
    }
}

registry.category("actions").add("farmer_management.dashboard", FarmerDashboard);
