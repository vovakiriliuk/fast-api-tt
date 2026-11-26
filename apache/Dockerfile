FROM httpd:2.4

COPY proxy.conf /usr/local/apache2/conf/extra/proxy.conf

RUN sed -i \
      -e 's/^#LoadModule proxy_module/LoadModule proxy_module/' \
      -e 's/^#LoadModule proxy_http_module/LoadModule proxy_http_module/' \
      /usr/local/apache2/conf/httpd.conf \
 && echo "Include conf/extra/proxy.conf" >> /usr/local/apache2/conf/httpd.conf