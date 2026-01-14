"""
Automated mitigation controller for the LAN Security System.
"""

import logging
import uuid
from datetime import datetime
from typing import Dict, Optional

from ..core.interfaces import (
    AttackType, MitigationController, MitigationResult, MitigationStrategy, SecurityAlert
)
from .strategies import (
    ARPSpoofingMitigationStrategy, DNSSpoofingMitigationStrategy, MACFloodingMitigationStrategy
)
from .cache_manager import CacheManager
from .traffic_filter import TrafficFilter


logger = logging.getLogger(__name__)


class AutomatedMitigationController(MitigationController):
    """Automated mitigation controller implementation."""
    
    def __init__(self):
        self.strategies: Dict[AttackType, MitigationStrategy] = {}
        self.active_mitigations: Dict[str, MitigationResult] = {}
        self.cache_manager = CacheManager()
        self.traffic_filter = TrafficFilter()
        
        # Register default mitigation strategies
        self._register_default_strategies()
    
    def _register_default_strategies(self) -> None:
        """Register default mitigation strategies for each attack type."""
        self.register_mitigation_strategy(
            AttackType.ARP_SPOOFING, 
            ARPSpoofingMitigationStrategy()
        )
        self.register_mitigation_strategy(
            AttackType.MAC_FLOODING, 
            MACFloodingMitigationStrategy()
        )
        self.register_mitigation_strategy(
            AttackType.DNS_SPOOFING, 
            DNSSpoofingMitigationStrategy()
        )
    
    def register_mitigation_strategy(self, attack_type: AttackType, strategy: MitigationStrategy) -> None:
        """Register a mitigation strategy for specific attack type."""
        self.strategies[attack_type] = strategy
        logger.info(f"Registered mitigation strategy for {attack_type.value}")
    
    def execute_mitigation(self, alert: SecurityAlert) -> MitigationResult:
        """Execute appropriate mitigation for the given alert."""
        logger.info(f"Executing mitigation for {alert.attack_type.value} attack from {alert.source_ip}")
        
        # Get the appropriate strategy for this attack type
        strategy = self.strategies.get(alert.attack_type)
        if not strategy:
            error_msg = f"No mitigation strategy registered for {alert.attack_type.value}"
            logger.error(error_msg)
            return MitigationResult(
                success=False,
                mitigation_id=str(uuid.uuid4()),
                actions_taken=[],
                timestamp=datetime.now(),
                error_message=error_msg
            )
        
        # Execute the mitigation strategy
        try:
            result = strategy.execute(alert)
            
            # If mitigation was successful, perform cache cleanup and traffic blocking
            if result.success:
                self._perform_cache_cleanup(alert, result)
                self._perform_traffic_blocking(alert, result)
                
                # Store the mitigation result for potential rollback
                self.active_mitigations[result.mitigation_id] = result
                logger.info(f"Successfully executed mitigation {result.mitigation_id}")
            else:
                logger.error(f"Mitigation execution failed: {result.error_message}")
            
            return result
            
        except Exception as e:
            error_msg = f"Exception during mitigation execution: {e}"
            logger.error(error_msg)
            return MitigationResult(
                success=False,
                mitigation_id=str(uuid.uuid4()),
                actions_taken=[],
                timestamp=datetime.now(),
                error_message=error_msg
            )
    
    def _perform_cache_cleanup(self, alert: SecurityAlert, result: MitigationResult) -> None:
        """Perform cache cleanup based on the attack type."""
        try:
            if alert.attack_type == AttackType.ARP_SPOOFING:
                # Mark ARP entries as poisoned and reset them
                self.cache_manager.mark_arp_entry_poisoned(alert.target_ip)
                if self.cache_manager.reset_arp_cache([alert.target_ip]):
                    result.actions_taken.append(f"Reset ARP cache for {alert.target_ip}")
                else:
                    logger.warning(f"Failed to reset ARP cache for {alert.target_ip}")
                    
            elif alert.attack_type == AttackType.DNS_SPOOFING:
                # Extract domain from the attack (simplified - in real implementation would parse DNS packet)
                # For now, we'll use a placeholder domain
                domain = "example.com"  # This would be extracted from the DNS packet
                self.cache_manager.mark_dns_entry_poisoned(domain)
                if self.cache_manager.flush_dns_cache([domain]):
                    result.actions_taken.append(f"Flushed DNS cache for {domain}")
                else:
                    logger.warning(f"Failed to flush DNS cache for {domain}")
                    
            elif alert.attack_type == AttackType.MAC_FLOODING:
                # For MAC flooding, perform general network state cleanup
                if self.cache_manager.cleanup_network_state(AttackType.MAC_FLOODING):
                    result.actions_taken.append("Performed MAC flooding cleanup")
                else:
                    logger.warning("Failed to perform MAC flooding cleanup")
                    
        except Exception as e:
            logger.error(f"Failed to perform cache cleanup: {e}")
    
    def _perform_traffic_blocking(self, alert: SecurityAlert, result: MitigationResult) -> None:
        """Perform traffic blocking to prevent further attacks from the source."""
        try:
            # Block the attack source
            success = self.traffic_filter.block_attack_source(alert, result.mitigation_id)
            
            if success:
                result.actions_taken.append(f"Blocked traffic from {alert.source_ip} ({alert.source_mac})")
                logger.info(f"Successfully blocked traffic from attack source {alert.source_ip}")
            else:
                logger.warning(f"Failed to block traffic from attack source {alert.source_ip}")
                
        except Exception as e:
            logger.error(f"Failed to perform traffic blocking: {e}")
    
    def rollback_mitigation(self, mitigation_id: str) -> bool:
        """Rollback a specific mitigation action."""
        logger.info(f"Rolling back mitigation {mitigation_id}")
        
        # Find the mitigation result
        mitigation_result = self.active_mitigations.get(mitigation_id)
        if not mitigation_result:
            logger.warning(f"No active mitigation found with ID {mitigation_id}")
            return False
        
        # Determine the attack type from the stored result
        # We need to find which strategy was used based on the actions taken
        strategy = self._get_strategy_for_mitigation(mitigation_result)
        if not strategy:
            logger.error(f"Could not determine strategy for mitigation {mitigation_id}")
            return False
        
        try:
            # Execute the rollback
            success = strategy.rollback(mitigation_id)
            
            if success:
                # Remove from active mitigations
                del self.active_mitigations[mitigation_id]
                logger.info(f"Successfully rolled back mitigation {mitigation_id}")
            else:
                logger.error(f"Failed to rollback mitigation {mitigation_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Exception during mitigation rollback: {e}")
            return False
    
    def _get_strategy_for_mitigation(self, mitigation_result: MitigationResult) -> Optional[MitigationStrategy]:
        """Determine which strategy was used for a mitigation based on actions taken."""
        actions = mitigation_result.actions_taken
        
        # Check for ARP spoofing mitigation patterns
        if any("Blocked MAC address" in action for action in actions):
            return self.strategies.get(AttackType.ARP_SPOOFING)
        
        # Check for MAC flooding mitigation patterns
        if any("Disabled switch port" in action for action in actions):
            return self.strategies.get(AttackType.MAC_FLOODING)
        
        # Check for DNS spoofing mitigation patterns
        if any("Blocked DNS server" in action for action in actions):
            return self.strategies.get(AttackType.DNS_SPOOFING)
        
        return None
    
    def get_active_mitigations(self) -> Dict[str, MitigationResult]:
        """Get all currently active mitigations."""
        return self.active_mitigations.copy()
    
    def get_mitigation_stats(self) -> Dict[str, int]:
        """Get mitigation statistics."""
        stats = {
            "total_mitigations": len(self.active_mitigations),
            "arp_spoofing_mitigations": 0,
            "mac_flooding_mitigations": 0,
            "dns_spoofing_mitigations": 0
        }
        
        for result in self.active_mitigations.values():
            actions = result.actions_taken
            if any("Blocked MAC address" in action for action in actions):
                stats["arp_spoofing_mitigations"] += 1
            elif any("Disabled switch port" in action for action in actions):
                stats["mac_flooding_mitigations"] += 1
            elif any("Blocked DNS server" in action for action in actions):
                stats["dns_spoofing_mitigations"] += 1
        
        return stats
    
    def get_cache_manager(self) -> CacheManager:
        """Get the cache manager instance."""
        return self.cache_manager
    
    def get_traffic_filter(self) -> TrafficFilter:
        """Get the traffic filter instance."""
        return self.traffic_filter
    
    def validate_mitigation_effectiveness(self, mitigation_id: str) -> bool:
        """Validate that a mitigation is effectively preventing attack traffic."""
        return self.traffic_filter.validate_mitigation_effectiveness(mitigation_id)
    
    def is_source_blocked(self, source_ip: str, source_mac: str = None) -> bool:
        """Check if a source is currently blocked."""
        return self.traffic_filter.is_source_blocked(source_ip, source_mac)