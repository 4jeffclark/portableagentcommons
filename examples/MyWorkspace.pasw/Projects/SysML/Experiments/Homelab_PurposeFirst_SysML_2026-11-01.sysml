package HomelabSystem {
	private import ScalarValues::*;
	
	doc /*
	 * Purpose-first SysML v2 model of a homelab system.
	 * Top-level parts express role/purpose; realizations show how they are built.
	 * Derived from pve-net01-design-r17.drawio and latest pfSense config.
	 * Fixed 2026-11-01 per Holarch findings: port keyword, port defs, redefinitions.
	 */
	
	// ========== Roles / Purposes ==========
	
	part def HouseFirewall {
		doc /* Provides the house network boundary: routing, firewalling, DHCP, VLANs */
		port wan : NetworkPort;
		port lanTrunk : NetworkPort;  // carries the internal VLANs
		
		// Logical interfaces the firewall must expose
		part lan : LogicalInterface {
			attribute subnet : String = "192.168.1.0/24";
			attribute gateway : String = "192.168.1.1";
		}
		part house : LogicalInterface {
			attribute subnet : String = "192.168.2.0/23";
			attribute gateway : String = "192.168.2.1";
			attribute vlan : Integer = 5;
		}
		part virtualCompute : LogicalInterface {
			attribute subnet : String = "172.21.2.0/24";
			attribute gateway : String = "172.21.2.1";
			attribute vlan : Integer = 100;
		}
		part tfyApp : LogicalInterface {
			attribute subnet : String = "192.168.168.0/24";
			attribute gateway : String = "192.168.168.1";
			attribute vlan : Integer = 4094;
		}
	}
	
	part def LogicalInterface {
		attribute subnet : String;
		attribute gateway : String;
		attribute vlan : Integer;
		port;
	}
	
	port def NetworkPort;
	
	part def L2Switch {
		doc /* Provides L2 switching and VLAN access/trunk ports for the house and lab */
		port uplinkTrunk : NetworkPort;
		// access ports for house devices, management, app nodes, etc.
	}
	
	part def ComputeHost {
		doc /* Hypervisor that hosts the firewall and other VMs */
		port wanPassthrough : NetworkPort;
		port lanTrunk : NetworkPort;
	}
	
	// ========== Realizations ==========
	
	part def PFSenseVM :> HouseFirewall {
		doc /* Concrete realization of HouseFirewall as a pfSense VM */
		attribute vmId : Integer = 100;
		attribute name : String = "houseFirewall";
		attribute hostname : String = "pfSense";
		
		// maps logical interfaces to the pfSense config
		part :>> lan {
			attribute ip : String = "192.168.1.1/24";  // native on vtnet1
		}
		part :>> house {
			attribute ip : String = "192.168.2.1/23";  // vtnet1.5
		}
		part :>> virtualCompute {
			attribute ip : String = "172.21.2.1/24";   // vtnet1.100
		}
		part :>> tfyApp {
			attribute ip : String = "192.168.168.1/24"; // vtnet1.4094
		}
	}
	
	part def PVEHost :> ComputeHost {
		doc /* Proxmox VE 9.2.2 host pve-net01 that runs the pfSense VM */
		attribute hostname : String = "pve-net01";
		attribute version : String = "9.2.2";
		
		part pfSense : PFSenseVM;  // the realization lives here
		
		// physical NICs
		part nic1 : PhysicalNIC { attribute role : String = "WAN"; }
		part nic0 : PhysicalNIC { attribute role : String = "LAN trunk"; }
		part nic2 : PhysicalNIC { attribute role : String = "mgt"; }
		part nic3 : PhysicalNIC { attribute role : String = "LAN trunk"; }
		part nic4 : PhysicalNIC { attribute role : String = "LAN trunk"; }
		part nic5 : PhysicalNIC { attribute role : String = "LAN trunk"; }
		part nic6 : PhysicalNIC { attribute role : String = "LAN trunk"; }
		part nic7 : PhysicalNIC { attribute role : String = "LAN trunk"; }
	}
	
	part def PhysicalNIC {
		attribute role : String;
		port;
	}
	
	part def CRS326 :> L2Switch {
		doc /* MikroTik CRS326-24G-2S+RM — L2 only */
		attribute model : String = "CRS326-24G-2S+RM";
		
		port ports[1..24] : SwitchPort;
		port sfpPlus1 : SwitchPort;
		port sfpPlus2 : SwitchPort;
	}
	
	port def SwitchPort {
		attribute number : Integer;
		attribute vlanMode : String; // access / trunk / untagged
		port;
	}
	
	// ========== System composition ==========
	
	part homelab {
		// Realization bindings typed directly
		part firewall : PFSenseVM;
		part switch : CRS326;
		part compute : PVEHost;
		
		// ISP handoff connects only to the firewall WAN
		part isp;
		connect isp to firewall.wan;
		
		// compute host provides the platform for the firewall
		// (firewall realization is contained in PVEHost)
		
		// LAN trunk from firewall/compute to switch
		connect compute.lanTrunk to switch.uplinkTrunk;
	}
}

// ran by Grok for Jeff Clark on project SysML (2026-11-01, Grok)
