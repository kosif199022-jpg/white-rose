! Parameterised wave profiles in the 180 x 320 ink grid.
program wavefront
  use iso_fortran_env, only: real64
  implicit none
  integer :: seed, j, n
  real(real64) :: u, ph, y
  character(16) :: arg
  call get_command_argument(1,arg)
  read(arg,*) seed
  do j=0,11
    ph=mod(seed,997)*0.051_real64+j*0.71_real64
    write(*,'(A,F6.3,1X,F6.3)',advance='no') '#85cbd7 0.85 ', j*0.042_real64, 0.39_real64+j*0.042_real64
    do n=0,59
      u=n/59.0_real64
      y=201+8*j+2.5*sin(18*u+ph)+1.3*sin(43*u-ph)+0.6*sin(77*u+ph)
      write(*,'(1X,F8.4,1X,F8.4)',advance='no') 4+172*u,y
    end do
    write(*,'(A)') ''
  end do
end program
