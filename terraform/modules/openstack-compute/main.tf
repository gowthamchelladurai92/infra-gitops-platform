terraform {
  required_providers {
    openstack = {
      source  = "terraform-provider-openstack/openstack"
      version = "~> 2.1.0"
    }
  }
}

resource "openstack_networking_secgroup_v2" "ocp_worker_sg" {
  name        = "${var.cluster_name}-worker-sg"
  description = "PCI-DSS hardened security group for OpenShift worker nodes"
}

# Allow internal cluster traffic only (Zero Trust - no 0.0.0.0/0 ingress)
resource "openstack_networking_secgroup_rule_v2" "internal_cluster" {
  direction         = "ingress"
  ethertype         = "IPv4"
  remote_group_id   = openstack_networking_secgroup_v2.ocp_worker_sg.id
  security_group_id = openstack_networking_secgroup_v2.ocp_worker_sg.id
}

# Encrypted Cinder block storage for etcd / container storage
resource "openstack_blockstorage_volume_v3" "worker_data" {
  count       = var.instance_count
  name        = "${var.cluster_name}-vol-${count.index}"
  size        = var.cinder_volume_size_gb
  volume_type = "LUKS-Encrypted-SSD"
  metadata    = var.compliance_tags
}

resource "openstack_compute_instance_v2" "ocp_worker" {
  count           = var.instance_count
  name            = "${var.cluster_name}-worker-${count.index}"
  image_name      = var.image_name
  flavor_name     = var.flavor_name
  security_groups = [openstack_networking_secgroup_v2.ocp_worker_sg.name]
  metadata        = var.compliance_tags

  network {
    name = var.network_name
  }

  block_device {
    uuid                  = openstack_blockstorage_volume_v3.worker_data[count.index].id
    source_type           = "volume"
    destination_type      = "volume"
    boot_index            = 0
    delete_on_termination = true
  }
}

output "ocp_worker" {
  description = "Provisioned OpenShift worker instances"
  value       = openstack_compute_instance_v2.ocp_worker
}
