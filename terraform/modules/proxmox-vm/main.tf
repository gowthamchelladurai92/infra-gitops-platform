terraform {
  required_providers {
    proxmox = {
      source  = "bpg/proxmox"
      version = "~> 0.66.0"
    }
  }
}

resource "proxmox_virtual_environment_vm" "migrated_banking_vm" {
  name        = "${var.vm_name_prefix}-pve-01"
  description = "Migrated from VMware ESXi - PCI-DSS Segmented VLAN"
  node_name   = var.target_node
  tags        = ["pci-dss", "vmware-migration", "production"]

  clone {
    vm_id = var.template_vm_id
  }

  cpu {
    cores = var.cpu_cores
    type  = "host"
  }

  memory {
    dedicated = var.memory_mb
  }

  network_device {
    bridge   = "vmbr0"
    vlan_id  = var.vlan_tag
    firewall = true
  }
}

output "migrated_banking_vm" {
  description = "Provisioned migrated banking virtual machine"
  value       = proxmox_virtual_environment_vm.migrated_banking_vm
}
