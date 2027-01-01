{# Read the immutable inputs through a view so the incremental strategy does
   not spill a second national table. Bound initial writes to regional groups. #}
{% materialization regional, adapter='duckdb' %}
  {% set target_table = this.incorporate(type='table') %}
  {% set source_view = api.Relation.create(database='temp', schema='main', identifier='input_' ~ this.identifier, type='view') %}
  {% set existing = load_relation(this) %}
  {% set key = config.require('partitioned_by') %}
  {% set wildcard = config.require('regional_glob') %}
  {% set paths = run_query("select file_name, num_rows from parquet_file_metadata('" ~ wildcard ~ "') order by file_name") %}
  {% if not paths.rows %}{{ exceptions.raise_compiler_error("Missing regional inputs") }}{% endif %}
  {% call statement('create_input') %}
    create or replace temporary view {{ source_view.identifier }} as {{ sql }}
  {% endcall %}
  {% if existing is none or should_full_refresh() %}
    {% call statement('init') %}
      set preserve_insertion_order=true;
      set threads=1;
      create or replace table {{ target_table }} as select * from {{ source_view }} limit 0;
      alter table {{ target_table }} set partitioned by ({{ key }})
    {% endcall %}
    {% for group in paths.rows | batch(config.require('write_group')) %}
      {% set files = [] %}
      {% for row in group %}
        {% do files.append("'" ~ row[0] | replace("'", "''") ~ "'") %}
      {% endfor %}
      {% set regional_sql = sql | replace("'" ~ wildcard ~ "'", "[" ~ files|join(",") ~ "]") %}
      {% if regional_sql == sql %}{{ exceptions.raise_compiler_error("Input pattern missing") }}{% endif %}
      {% set n = group | map(attribute=1) | sum | int %}
      {% do log("Writing " ~ n ~ " rows from " ~ group[0][0], info=True) %}
      {% for pos in range(0, n, 750000) %}
        {% call statement('write_region') %}
          insert into {{ target_table }} by name {{ regional_sql }}
          {% if n > 750000 %}limit 750000 offset {{ pos }}{% endif %}
        {% endcall %}
      {% endfor %}
    {% endfor %}
    {% call statement('main') %}select 1{% endcall %}
  {% else %}
    {% set columns = adapter.get_columns_in_relation(target_table) %}
    {% if replace_partitions_shape(columns) != replace_partitions_shape(adapter.get_columns_in_relation(source_view)) %}
      {{ exceptions.raise_compiler_error("Schema changed. Review before rebuilding.") }}
    {% endif %}
    {% set update = get_incremental_replace_partitions_sql({'target_relation':target_table,'temp_relation':source_view,'dest_columns':columns}) %}
    {% call statement('main') %}{{ update }}{% endcall %}
  {% endif %}
  {% call statement('finish') %}drop view {{ source_view }}{% endcall %}
  {% do adapter.commit() %}
  {{ return({'relations':[target_table]}) }}
{% endmaterialization %}
