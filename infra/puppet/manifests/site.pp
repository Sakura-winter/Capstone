# Puppet Manifest: Hiredge Platform Node Configuration
# Ensures Docker, Nagios NRPE monitoring agent, and base runtime directories are enforced.

node default {
  # 1. Core packages required on application & monitoring nodes
  package { ['docker.io', 'curl', 'git', 'nagios-nrpe-server', 'nagios-plugins']:
    ensure => installed,
  }

  # 2. Ensure Docker daemon is running and enabled on boot
  service { 'docker':
    ensure  => running,
    enable  => true,
    require => Package['docker.io'],
  }

  # 3. Ensure Nagios NRPE agent is running for host-level metrics
  service { 'nagios-nrpe-server':
    ensure  => running,
    enable  => true,
    require => Package['nagios-nrpe-server'],
  }

  # 4. Application deployment directory
  file { '/opt/hiredge':
    ensure => directory,
    owner  => 'root',
    group  => 'root',
    mode   => '0755',
  }

  # 5. Nagios NRPE allowed hosts configuration
  file { '/etc/nagios/nrpe.d/hiredge.cfg':
    ensure  => file,
    content => "allowed_hosts=127.0.0.1,::1,10.0.0.0/8,172.16.0.0/12\n",
    notify  => Service['nagios-nrpe-server'],
    require => Package['nagios-nrpe-server'],
  }
}
