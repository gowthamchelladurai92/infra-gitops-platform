terraform {
  required_version = ">= 1.6.0"
}

module "ocp_openstack_workers" {
  source         = "../../modules/openstack-compute"
  cluster_name   = "ocp-fin-prod"
  instance_count = 3
  network_name   = "banking-ovn-private-net"
}

module "legacy_core_migrated_vm" {
  source         = "../../modules/proxmox-vm"
  vm_name_prefix = "core-ledger-db"
  vlan_tag       = 205
}
