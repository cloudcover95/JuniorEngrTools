# JuniorEngrTools/inventory/bom_manager.py
# BOM management with Obsidian export.
# Parquet is optional and opt-in only: no default write, and never a
# default ./02_Assets path (forbidden storage). Pass out_path explicitly.

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except ImportError:
    pa = pq = None

from ..core.parquet_engineering_schema import ENGINEERING_SCHEMA_V3

class BOMManager:
    def create_bom(self, project_id, parts, version=1, out_path=None):
        bom = {'project_id': project_id, 'parts': list(parts),
               'version': version, 'written': None}
        if out_path is None:
            return bom
        if pa is None:
            raise RuntimeError("pyarrow not installed; cannot write parquet BOM")
        data = {'id': [str(project_id)], 'category': ['bom'],
                'data': [[]], 'metadata': [{'parts': str(parts)}],
                'bitnet_embedding': [None], 'version': [version]}
        table = pa.table(data).cast(ENGINEERING_SCHEMA_V3)
        pq.write_table(table, out_path)
        bom['written'] = out_path
        return bom

    def export_to_obsidian(self, project_id):
        return f'---\ntags: [bom, engineering]\n---\n# BOM for {project_id}\n- Versioned and flattened available in Parquet'
