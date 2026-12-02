{#
    Prints mb megabytes to the task's output: 1,024 lines of about 1 KB per
    megabyte, through dbt's own log, as a loud model would. Runs only when dbt
    executes the hook, never while it parses.
#}
{% macro bench_shout(mb) %}
  {% if execute %}
    {% set pad = 'x' * 980 %}
    {% for i in range(mb * 1024) %}
      {{ log('bench_shout ' ~ ('%07d' | format(i)) ~ ' ' ~ pad, info=True) }}
    {% endfor %}
  {% endif %}
  select 1
{% endmacro %}
