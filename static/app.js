// phase4/static/app.js

const socket = io();

let itemsData = {};
let containersData = {};
let currentRole = 'client';

// DOM Elements
const roleSelector = document.getElementById('user-role');
const statusIndicator = document.querySelector('.status-indicator');
const statusText = document.querySelector('.status-text');
const containersGrid = document.getElementById('containers-grid');
const unassignedItemsList = document.getElementById('unassigned-items-list');

// Modals
const modalContainer = document.getElementById('modal-container');
const modalItem = document.getElementById('modal-item');
const modalEdit = document.getElementById('modal-edit-location');

// Forms
const formContainer = document.getElementById('form-container');
const formItem = document.getElementById('form-item');
const formEdit = document.getElementById('form-edit-location');

// Role Handling
roleSelector.addEventListener('change', (e) => {
    currentRole = e.target.value;
    document.body.className = `role-${currentRole}`;
});

// Socket Connection
socket.on('connect', () => {
    statusIndicator.classList.add('connected');
    statusText.textContent = 'Live';
    fetchInitialData();
});

socket.on('disconnect', () => {
    statusIndicator.classList.remove('connected');
    statusText.textContent = 'Disconnected';
});

// Socket Events
socket.on('state_changed', (msg) => {
    console.log('State changed:', msg);
    const { type, data } = msg;

    if (type === 'item_created') {
        const item = data.item;
        itemsData[item.trackingId || data.id] = item;
    } else if (type === 'item_updated') {
        itemsData[data.trackingId || data.id] = data;
    } else if (type === 'item_deleted') {
        delete itemsData[data.id];
    } else if (type === 'container_created' || type === 'container_updated') {
        containersData[data.cid] = data;
    } else if (type === 'container_deleted') {
        delete containersData[data.cid];
    }

    renderAll();
});

// Fetch Initial Data
async function fetchInitialData() {
    try {
        const [itemsRes, containersRes] = await Promise.all([
            fetch('/items').then(r => r.json()),
            fetch('/containers').then(r => r.json())
        ]);

        if (itemsRes.result === 'success') {
            itemsData = {};
            itemsRes.value.forEach(item => {
                itemsData[item.trackingId || item.id] = item;
            });
        }

        if (containersRes.result === 'success') {
            containersData = {};
            containersRes.value.forEach(cont => {
                containersData[cont.cid] = cont;
            });
        }

        renderAll();
    } catch (err) {
        console.error('Failed to fetch initial data:', err);
    }
}

// Render Logic
function renderAll() {
    // Find assigned items
    const assignedItemIds = new Set();
    Object.values(containersData).forEach(cont => {
        (cont.items || []).forEach(id => assignedItemIds.add(id));
    });

    // Render containers with their items
    renderContainers(assignedItemIds);

    // Render unassigned items
    const unassignedItems = Object.values(itemsData).filter(item => {
        const id = item.trackingId || item.id;
        return !assignedItemIds.has(id);
    });
    renderUnassignedItems(unassignedItems);
}

function renderContainers(assignedItemIds) {
    containersGrid.innerHTML = '';

    const containers = Object.values(containersData);
    if (containers.length === 0) {
        containersGrid.innerHTML = '<div class="empty-state">No containers available.</div>';
        return;
    }

    containers.forEach(cont => {
        const card = document.createElement('div');
        card.className = 'card';

        let itemsHtml = '';
        if (cont.items && cont.items.length > 0) {
            itemsHtml = `<div class="list" style="margin-top: 0.5rem">` + cont.items.map(itemId => {
                const item = itemsData[itemId];
                if (!item) return `<div class="badge">Item: #${itemId}</div>`;
                return `
                    <div class="item-row" style="padding: 0.5rem; background: rgba(0,0,0,0.2);">
                        <div class="item-row-header">
                            <span style="font-weight: 500; font-size: 0.85rem">#${item.trackingId || item.id}</span>
                            <button class="btn btn-sm btn-danger admin-only" onclick="unloadItem('${cont.cid}', '${item.trackingId || item.id}')">Unload</button>
                        </div>
                        <div class="text-secondary" style="font-size:0.75rem;">To: ${item.recipnam || 'Unknown'} (${item.recipaddr || '-'})</div>
                    </div>
                `;
            }).join('') + `</div>`;
        } else {
            itemsHtml = `<div class="text-secondary" style="font-size:0.85rem; font-style:italic; margin-top:0.5rem">Empty</div>`;
        }

        card.innerHTML = `
            <div class="card-header">
                <div>
                    <div class="card-title">${cont.cid}</div>
                    <div class="card-subtitle">${cont.description}</div>
                </div>
                <span class="badge ${cont.type || 'standard'}">${cont.type || 'Standard'}</span>
            </div>
            <div class="card-body">
                <div><strong>Location:</strong> [${cont.loc ? cont.loc.join(', ') : '0, 0'}]</div>
                <div style="margin-top: 1rem; border-top: 1px solid var(--border-color); padding-top: 0.5rem;">
                    <strong>Loaded Items (${cont.items ? cont.items.length : 0})</strong>
                    ${itemsHtml}
                </div>
            </div>
            <div class="card-footer admin-only">
                <button class="btn btn-sm" style="background-color: var(--border-color); color: white;" onclick="openEditLocationModal('${cont.cid}')">Update Location</button>
                <button class="btn btn-sm btn-danger" onclick="deleteContainer('${cont.cid}')">Delete</button>
            </div>
        `;
        containersGrid.appendChild(card);
    });
}

function renderUnassignedItems(items) {
    unassignedItemsList.innerHTML = '';

    if (items.length === 0) {
        unassignedItemsList.innerHTML = '<div class="empty-state">No unassigned cargo items.</div>';
        return;
    }

    items.forEach(item => {
        const id = item.trackingId || item.id;
        const row = document.createElement('div');
        row.className = 'item-row';

        // Build container options
        const containerOptions = Object.values(containersData).map(c =>
            `<option value="${c.cid}">${c.cid} - ${c.description}</option>`
        ).join('');

        row.innerHTML = `
            <div class="item-row-header">
                <div>
                    <strong>#${id}</strong>
                    <span class="badge ${item.state === 'delivered' ? 'success' : ''}" style="margin-left:0.5rem">${item.state || 'active'}</span>
                </div>
                <div>
                    <button class="btn btn-sm btn-danger admin-only" onclick="deleteItem('${id}')">Delete</button>
                </div>
            </div>
            <div style="font-size: 0.85rem">
                <strong>From:</strong> ${item.sendernam || 'N/A'} <br>
                <strong>To:</strong> ${item.recipnam || 'N/A'} (${item.recipaddr || 'N/A'})
            </div>
            <div class="item-row-actions admin-only" style="align-items: center; margin-top: 0.5rem">
                <select id="select-cont-${id}" class="action-select">
                    <option value="">Select container...</option>
                    ${containerOptions}
                </select>
                <button class="btn btn-sm btn-primary" onclick="loadItem('${id}')">Load</button>
            </div>
        `;
        unassignedItemsList.appendChild(row);
    });
}

// Global actions attached to window
window.deleteItem = async (id) => {
    if (!confirm('Are you sure you want to delete this item?')) return;
    await fetch(`/items/${id}?role=${currentRole}`, { method: 'DELETE' });
};

window.deleteContainer = async (cid) => {
    if (!confirm('Are you sure you want to delete this container?')) return;
    await fetch(`/containers/${cid}?role=${currentRole}`, { method: 'DELETE' });
};

window.loadItem = async (itemId) => {
    const select = document.getElementById(`select-cont-${itemId}`);
    const cid = select.value;
    if (!cid) return alert('Select a container first');

    const res = await fetch(`/containers/${cid}/items?role=${currentRole}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: [itemId] })
    });

    const data = await res.json();
    if (data.result === 'error') {
        alert(data.reason);
    }
};

window.unloadItem = async (cid, itemId) => {
    await fetch(`/containers/${cid}/items/${itemId}?role=${currentRole}`, { method: 'DELETE' });
};

window.openEditLocationModal = (cid) => {
    const cont = containersData[cid];
    if (cont) {
        document.getElementById('edit-cid').value = cid;
        document.getElementById('edit-lat').value = cont.loc ? cont.loc[0] : 0;
        document.getElementById('edit-lng').value = cont.loc ? cont.loc[1] : 0;
        modalEdit.classList.remove('hidden');
    }
};

// Modal handlers
document.getElementById('btn-new-container').onclick = () => modalContainer.classList.remove('hidden');
document.getElementById('btn-new-item').onclick = () => modalItem.classList.remove('hidden');
document.getElementById('btn-close-container-modal').onclick = () => modalContainer.classList.add('hidden');
document.getElementById('btn-close-item-modal').onclick = () => modalItem.classList.add('hidden');
document.getElementById('btn-close-edit-modal').onclick = () => modalEdit.classList.add('hidden');

// Form Submissions
formContainer.onsubmit = async (e) => {
    e.preventDefault();
    const payload = {
        cid: document.getElementById('cont-cid').value,
        description: document.getElementById('cont-desc').value,
        type: document.getElementById('cont-type').value,
        loc: [
            parseFloat(document.getElementById('cont-lat').value),
            parseFloat(document.getElementById('cont-lng').value)
        ]
    };

    const res = await fetch(`/containers?role=${currentRole}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });

    if (res.ok) {
        modalContainer.classList.add('hidden');
        formContainer.reset();
    } else {
        const err = await res.json();
        alert(err.reason || 'Failed to create container');
    }
};

formItem.onsubmit = async (e) => {
    e.preventDefault();
    const payload = {
        sendernam: document.getElementById('item-sender').value,
        recipnam: document.getElementById('item-recip').value,
        recipaddr: document.getElementById('item-addr').value,
        owner: document.getElementById('item-owner').value
    };

    const res = await fetch(`/items?role=${currentRole}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });

    if (res.ok) {
        modalItem.classList.add('hidden');
        formItem.reset();
    } else {
        const err = await res.json();
        alert(err.reason || 'Failed to create item');
    }
};

formEdit.onsubmit = async (e) => {
    e.preventDefault();
    const cid = document.getElementById('edit-cid').value;
    const payload = {
        loc: [
            parseFloat(document.getElementById('edit-lat').value),
            parseFloat(document.getElementById('edit-lng').value)
        ]
    };

    const res = await fetch(`/containers/${cid}?role=${currentRole}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });

    if (res.ok) {
        modalEdit.classList.add('hidden');
    } else {
        const err = await res.json();
        alert(err.reason || 'Failed to update location');
    }
};
