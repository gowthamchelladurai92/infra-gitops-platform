output "openstack_worker_names" {
  value = module.ocp_openstack_workers.ocp_worker[*].name
}

output "proxmox_vm_name" {
  value = module.legacy_core_migrated_vm.migrated_banking_vm.name
}
