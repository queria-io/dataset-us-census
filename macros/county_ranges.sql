{# A record produces zero to two sides. Do not paginate using source row counts. #}
{% materialization county_ranges, adapter='duckdb' %}
  {% set target_table = this.incorporate(type='table') %}
  {% set source_view = api.Relation.create(database='temp', schema='main', identifier='input_' ~ this.identifier, type='view') %}
  {% set existing = load_relation(this) %}
  {% call statement('create_input') %}
    create or replace temporary view {{ source_view.identifier }} as {{ sql }}
  {% endcall %}
  {% if existing is none or should_full_refresh() %}
    {% set counties = run_query("select distinct county_code from " ~ ref('tiger_addrfeat') ~ " order by 1") %}
    {% if not counties.rows %}{{ exceptions.raise_compiler_error('No ADDRFEAT counties') }}{% endif %}
    {% call statement('init') %}
      create or replace table {{ target_table }} as select * from {{ source_view }} limit 0;
      alter table {{ target_table }} set partitioned by (county_code)
    {% endcall %}
    {% for batch in counties.rows | batch(8) %}
      {% set codes = [] %}
      {% for row in batch %}
        {% if not modules.re.fullmatch('[0-9]{5}', row[0]) %}{{ exceptions.raise_compiler_error('Invalid county') }}{% endif %}
        {% do codes.append("'" ~ row[0] ~ "'") %}
      {% endfor %}
      {% call statement('batch') %}
        insert into {{ target_table }} by name
        select * from {{ source_view }} where county_code in ({{ codes|join(',') }})
      {% endcall %}
    {% endfor %}
    {% call statement('main') %}select 1{% endcall %}
  {% else %}
    {% set columns = adapter.get_columns_in_relation(target_table) %}
    {% if replace_partitions_shape(columns) != replace_partitions_shape(adapter.get_columns_in_relation(source_view)) %}
      {{ exceptions.raise_compiler_error('Review schema changes before refresh.') }}
    {% endif %}
    {% set update = get_incremental_replace_partitions_sql({'target_relation':target_table,'temp_relation':source_view,'dest_columns':columns}) %}
    {% call statement('main') %}{{ update }}{% endcall %}
  {% endif %}
  {% call statement('finish') %}drop view {{ source_view }}{% endcall %}
  {% do adapter.commit() %}
  {{ return({'relations':[target_table]}) }}
{% endmaterialization %}
