"""
Cross-Checker & Reconciliation Engine:
Reconciles official OGRA rates against Pakistan State Oil (PSO) site rates.
Produces validation statuses, identifies variances, and logs audit notes.
"""

class FuelCrossChecker:
    @staticmethod
    def reconcile_rates(date_obj, ogra_data, pso_data):
        """
        Cross-check OGRA data with Pakistan State Oil (PSO) data for a given effective date.
        Returns a reconciled record:
        {
            'date': date_obj,
            'ogra_diesel': float or None,
            'pso_diesel': float or None,
            'reconciled_diesel': float,
            'ogra_petrol': float or None,
            'pso_petrol': float or None,
            'reconciled_petrol': float,
            'diesel_status': str,
            'petrol_status': str,
            'overall_status': str,
            'primary_source': 'OGRA' | 'PSO',
            'pso_source_url': str,
            'notes': str
        }
        """
        ogra_hsd = ogra_data.get("diesel_rate") if ogra_data else None
        ogra_ms = ogra_data.get("petrol_rate") if ogra_data else None

        pso_hsd = pso_data.get("diesel_rate") if pso_data else None
        pso_ms = pso_data.get("petrol_rate") if pso_data else None
        pso_url = pso_data.get("source_url", "https://psopk.com/fuel-prices/pol/archives") if pso_data else ""

        # Determine Primary Source
        if ogra_hsd is not None or ogra_ms is not None:
            primary_source = "OGRA"
        elif pso_hsd is not None or pso_ms is not None:
            primary_source = "PSO"
        else:
            primary_source = "UNKNOWN"

        # Reconcile Diesel (HSD)
        rec_hsd, hsd_status, hsd_note = FuelCrossChecker._compare_single_product(
            "Diesel", ogra_hsd, pso_hsd
        )

        # Reconcile Petrol (MS)
        rec_ms, ms_status, ms_note = FuelCrossChecker._compare_single_product(
            "Petrol", ogra_ms, pso_ms
        )

        # Overall Status
        if primary_source == "OGRA":
            if hsd_status in ["MATCH", "MATCH (ROUNDING)"] and ms_status in ["MATCH", "MATCH (ROUNDING)", "N/A"]:
                overall = "VERIFIED (OGRA & PSO MATCH)"
            elif pso_hsd is not None or pso_ms is not None:
                overall = "RECONCILED (OGRA PREFERRED)"
            else:
                overall = "OGRA OFFICIAL"
        else:
            overall = "VERIFIED (PSO ONLY - OGRA UNAVAILABLE)"

        notes = f"{hsd_note}; {ms_note}".strip("; ")

        return {
            "date": date_obj,
            "ogra_diesel": ogra_hsd,
            "pso_diesel": pso_hsd,
            "reconciled_diesel": rec_hsd or 0.0,
            "ogra_petrol": ogra_ms,
            "pso_petrol": pso_ms,
            "reconciled_petrol": rec_ms or 0.0,
            "diesel_status": hsd_status,
            "petrol_status": ms_status,
            "overall_status": overall,
            "primary_source": primary_source,
            "pso_source_url": pso_url,
            "notes": notes
        }

    @staticmethod
    def _compare_single_product(product_name, ogra_val, pso_val):
        """Compare values between OGRA and PSO for a specific product."""
        if ogra_val is not None and pso_val is not None:
            diff = abs(ogra_val - pso_val)
            if diff < 0.02:
                return ogra_val, "MATCH", f"{product_name} exact match between OGRA and PSO (Rs. {ogra_val:.2f})"
            elif diff < 0.50:
                return ogra_val, "MATCH (ROUNDING)", f"{product_name} matches within rounding (OGRA {ogra_val:.2f}, PSO {pso_val:.2f})"
            else:
                return ogra_val, "VARIANCE", f"{product_name} variance: OGRA {ogra_val:.2f} vs PSO {pso_val:.2f} (Diff: Rs. {diff:.2f})"
        elif ogra_val is not None:
            return ogra_val, "OGRA_ONLY", f"{product_name} confirmed via official OGRA notification (Rs. {ogra_val:.2f})"
        elif pso_val is not None:
            return pso_val, "PSO_ONLY", f"{product_name} confirmed via PSO site tariff (Rs. {pso_val:.2f}) [OGRA unavailable]"
        else:
            return None, "UNAVAILABLE", f"{product_name} not available in digital records"
