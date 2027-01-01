{{ config(materialized='ephemeral') }}
select * from read_parquet('data/tiger/*.parquet')
