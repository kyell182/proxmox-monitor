GIB = 1024**3

RESOURCES = [
    {"id": "node/pve1", "type": "node", "node": "pve1", "status": "online", "cpu": 0.16, "mem": 8 * GIB, "maxmem": 16 * GIB, "uptime": 3_542_400},
    {"id": "node/pve2", "type": "node", "node": "pve2", "status": "offline"},
    {"id": "qemu/100", "type": "qemu", "node": "pve1", "name": "jellyfin", "status": "running", "cpu": 0.18, "mem": 2 * GIB, "maxmem": 4 * GIB, "disk": 0, "maxdisk": 32 * GIB, "netin": 1000, "netout": 2000, "tags": "media;always-on"},
    {"id": "qemu/101", "type": "qemu", "node": "pve1", "name": "proxy", "status": "stopped", "tags": "always-on"},
    {"id": "lxc/200", "type": "lxc", "node": "pve1", "name": "gezinsbord", "status": "running", "cpu": 0.01, "mem": GIB, "maxmem": 4 * GIB, "disk": 2 * GIB, "maxdisk": 8 * GIB, "netin": 10, "netout": 20},
    {"id": "qemu/900", "type": "qemu", "node": "pve1", "name": "template-debian", "status": "stopped", "template": 1},
    {"id": "storage/pve1/local-lvm", "type": "storage", "node": "pve1", "storage": "local-lvm", "disk": 710 * GIB, "maxdisk": 1000 * GIB},
    {"id": "storage/pve1/ceph", "type": "storage", "node": "pve1", "storage": "ceph", "shared": 1, "disk": 50 * GIB, "maxdisk": 100 * GIB},
    {"id": "storage/pve2/ceph", "type": "storage", "node": "pve2", "storage": "ceph", "shared": 1, "disk": 50 * GIB, "maxdisk": 100 * GIB},
]
