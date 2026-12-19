variable "vm_name_prefix" {
  type        = string
  description = "Name prefix for the migrated banking VM"
}

variable "target_node" {
  type    = string
  default = "pve-node-01"
}

variable "template_vm_id" {
  type    = number
  default = 9000
}

variable "cpu_cores" {
  type    = number
  default = 4
}

variable "memory_mb" {
  type    = number
  default = 8192
}

variable "vlan_tag" {
  type        = number
  description = "PCI-DSS segmented VLAN tag"
}
