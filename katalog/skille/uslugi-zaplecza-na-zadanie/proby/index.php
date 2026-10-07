<?php
echo "PHP " . phpversion() . " przez fpm-fcgi; opcache=" . (ini_get('opcache.enable') ? '1' : '0');
