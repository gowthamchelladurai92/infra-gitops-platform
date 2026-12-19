variable "cluster_name" {
  type        = string
  description = "Name prefix for OpenShift worker nodes on OpenStack"
}

variable "instance_count" {
  type    = number
  default = 3
}

variable "flavor_name" {
  type    = string
  default = "m1.xlarge"
}

variable "image_name" {
  type    = string
  default = "rhcos-4.16-x86_64"
}

variable "network_name" {
  type        = string
  description = "Neutron OVN private banking VLAN/network"
}

variable "cinder_volume_size_gb" {
  type    = number
  default = 120
}

variable "compliance_tags" {
  type = map(string)
  default = {
    DataClassification = "PCI-DSS"
    CostCenter         = "CORE-BANKING-01"
  }
}
