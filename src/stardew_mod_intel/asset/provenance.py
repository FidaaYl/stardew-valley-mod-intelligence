# -*- coding: utf-8 -*-
"""Linear asset provenance stack and ownership determination."""
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from stardew_mod_intel.asset.operations import AssetOperationType, AssetPatch, CanonicalAssetCategory

@dataclass
class AssetProvenanceLayer:
    """A single modification layer applied to an asset."""
    order_index: int
    mod_unique_id: str
    operation: AssetOperationType
    target_area_str: Optional[str] = None
    data_key: Optional[str] = None
    is_destructive_override: bool = False
    details: Dict[str, Any] = field(default_factory=dict)

@dataclass
class FinalOwnershipReport:
    """Summary of final asset ownership and override resolution."""
    asset_path: str
    category: CanonicalAssetCategory
    base_state: str = "Vanilla"
    final_owner_mod_id: str = "Vanilla"
    total_layers: int = 0
    destructive_override_occurred: bool = False
    sub_element_owners: Dict[str, str] = field(default_factory=dict)  # sub-key or coord -> winning mod
    is_ambiguous: bool = False

@dataclass
class AssetProvenanceChain:
    """Full transformation stack for a single canonical asset: Vanilla -> Mod A -> Mod B."""
    asset_path: str
    category: CanonicalAssetCategory
    layers: List[AssetProvenanceLayer] = field(default_factory=list)

    def add_layer(self, patch: AssetPatch) -> None:
        idx = len(self.layers) + 1
        is_dest = (patch.operation == AssetOperationType.REPLACE)
        area_str = f"[{patch.target_area.x},{patch.target_area.y},{patch.target_area.width}x{patch.target_area.height}]" if patch.target_area else None
        
        layer = AssetProvenanceLayer(
            order_index=idx,
            mod_unique_id=patch.mod_unique_id,
            operation=patch.operation,
            target_area_str=area_str,
            data_key=patch.data_key,
            is_destructive_override=is_dest,
            details={"priority": patch.priority}
        )
        self.layers.append(layer)

    def determine_final_ownership(self) -> FinalOwnershipReport:
        """Compute which mod possesses final ownership of each component of the asset."""
        if not self.layers:
            return FinalOwnershipReport(
                asset_path=self.asset_path,
                category=self.category,
                base_state="Vanilla",
                final_owner_mod_id="Vanilla",
                total_layers=0
            )

        final_owner = "Vanilla"
        destructive = False
        sub_owners: Dict[str, str] = {}
        ambiguous = False

        for layer in self.layers:
            if layer.operation == AssetOperationType.UNKNOWN:
                ambiguous = True

            if layer.operation == AssetOperationType.REPLACE:
                final_owner = layer.mod_unique_id
                destructive = True
                sub_owners = {"* (Entire Asset)": layer.mod_unique_id}
            elif layer.operation in (AssetOperationType.ADD, AssetOperationType.PATCH) and layer.data_key:
                sub_owners[f"key:{layer.data_key}"] = layer.mod_unique_id
                if final_owner == "Vanilla":
                    final_owner = layer.mod_unique_id
            elif layer.operation == AssetOperationType.OVERLAY and layer.target_area_str:
                sub_owners[f"rect:{layer.target_area_str}"] = layer.mod_unique_id
                if final_owner == "Vanilla":
                    final_owner = layer.mod_unique_id
            elif layer.operation == AssetOperationType.ALTERNATIVE:
                sub_owners[f"variant:{layer.mod_unique_id}"] = layer.mod_unique_id
            else:
                if final_owner == "Vanilla":
                    final_owner = layer.mod_unique_id

        return FinalOwnershipReport(
            asset_path=self.asset_path,
            category=self.category,
            base_state="Vanilla",
            final_owner_mod_id=final_owner,
            total_layers=len(self.layers),
            destructive_override_occurred=destructive,
            sub_element_owners=sub_owners,
            is_ambiguous=ambiguous
        )

    def format_provenance_diagram(self) -> str:
        """Render a human-readable visual diagram of the provenance chain."""
        lines = [f"Asset: {self.asset_path} ({self.category.value})", "Vanilla (Base Baseline)"]
        for layer in self.layers:
            op_tag = f"[{layer.operation.value}]"
            sub_detail = f" (Key: {layer.data_key})" if layer.data_key else (f" (Area: {layer.target_area_str})" if layer.target_area_str else "")
            dest_tag = " *DESTRUCTIVE OVERRIDE*" if layer.is_destructive_override else ""
            lines.append(f"  v\n{layer.mod_unique_id} {op_tag}{sub_detail}{dest_tag}")
        return "\n".join(lines)
