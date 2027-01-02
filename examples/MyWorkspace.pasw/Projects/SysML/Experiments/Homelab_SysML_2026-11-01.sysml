package HomelabSystem {
	private import ScalarValues::*;
	
	doc /*
	 * High-level SysML v2 model of a homelab system.
	 * Derived from pve-net01-design-r17.drawio and latest pfSense config.
	 * Focus: structure, interfaces, VLANs, and key allocations.
	 * Fixed 2026-11-01 per Holarch findings: port keyword and port defs.
	 */
	
	// External boundary
	part def ISPHandoff {
		port handoff : NetPort;  // ISP demarcation
	}
	
	// Generic Ethernet link endpoint
	port def NetPort;
	
	// Core physical / virtual infrastructure
	part def PVEHost {
		doc /* Proxmox VE 9.2.2 host pve-net01 */
		attribute hostname : String = "pve-net01";
		attribute version : String = "9.2.2";
		
		part nic0 : NIC;  // LAN trunk / mgmt
		part nic1 : NIC;  // WAN
		part nic2 : NIC;  // mgt
		part nic3 : NIC;  // LAN trunk
		part nic4 : NIC;  // LAN trunk
		part nic5 : NIC;  // LAN trunk
		part nic6 : NIC;  // LAN trunk
		part nic7 : NIC;  // LAN trunk
		
		part pfSenseVM : PFSense {
			attribute vmId : Integer = 100;
			attribute name : String = "houseFirewall";
		}
	}
	
	part def NIC {
		attribute role : String;
		port trunk : NetPort;
	}
	
	part def PFSense {
		doc /* pfSense VM acting as house firewall / router */
		attribute hostname : String = "pfSense";
		
		part wan : Interface {
			attribute descr : String = "WAN";
			attribute ipMode : String = "dhcp";
		}
		part lan : Interface {
			attribute descr : String = "LAN";
			attribute ip : String = "192.168.1.1/24";
			// native VLAN 1
		}
		part virtualCompute : Interface {
			attribute descr : String = "VirtualCompute";
			attribute vlan : Integer = 100;
			attribute ip : String = "172.21.2.1/24";
		}
		part house5 : Interface {
			attribute descr : String = "House_5";
			attribute vlan : Integer = 5;
			attribute ip : String = "192.168.2.1/23";
			// DHCP range 192.168.3.1–250
		}
		part tfy168 : Interface {
			attribute descr : String = "tfy168";
			attribute vlan : Integer = 4094;
			attribute ip : String = "192.168.168.1/24";
		}
	}
	
	part def Interface {
		attribute descr : String;
		attribute vlan : Integer;
		attribute ip : String;
		port link : NetPort;
	}
	
	// L2 switch
	part def CRS326 {
		doc /* MikroTik CRS326-24G-2S+RM — L2 only */
		attribute model : String = "CRS326-24G-2S+RM";
		attribute role : String = "L2 switch";
		
		// ports 1–24 + sfp+
		port ports[1..24] : SwitchPort;
		port sfpPlus1 : SwitchPort;
		port sfpPlus2 : SwitchPort;
		
		// named access/trunk ports used in the system wiring
		port ether1 :> ports;  // pve nic3 LAN trunk
		port ether2 :> ports;  // appNode1 mgmt
		port ether3 :> ports;  // appNode2 mgmt
		port ether4 :> ports;  // appNode3 mgmt
	}
	
	port def SwitchPort :> NetPort {
		attribute number : Integer;
		attribute vlanMode : String; // access / trunk / untagged
	}
	
	// Application cluster nodes (from diagram)
	part def AppClusterNode {
		attribute nodeId : Integer;
		part nic0 : NIC; // mgmt
		part nic1 : NIC; // app trunk (vmbr1)
		part nic2 : NIC; // app trunk (vmbr2)
		// additional nics for IPMI etc.
	}
	
	// System composition
	part system : HomelabSystemUsage;
	
	part def HomelabSystemUsage {
		part isp : ISPHandoff;
		part pve : PVEHost;
		part switch : CRS326;
		part appNode1 : AppClusterNode;
		part appNode2 : AppClusterNode;
		part appNode3 : AppClusterNode;
		
		// Key connections (simplified)
		// ISP -> pve.nic1 (WAN) -> pfSense.wan
		connect isp.handoff to pve.nic1.trunk;
		connect pve.nic1.trunk to pve.pfSenseVM.wan.link;
		
		// pve LAN trunk -> pfSense LAN side (VLANs ride this trunk)
		connect pve.nic0.trunk to pve.pfSenseVM.lan.link;
		
		// pve LAN trunks -> switch
		connect pve.nic0.trunk to switch.sfpPlus1;
		connect pve.nic3.trunk to switch.ether1;
		
		// switch access ports -> app nodes (mgmt)
		connect switch.ether2 to appNode1.nic0.trunk;
		connect switch.ether3 to appNode2.nic0.trunk;
		connect switch.ether4 to appNode3.nic0.trunk;
	}
}

// ran by Grok for Jeff Clark on project SysML (2026-11-01, Grok)
